from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Query, Request, Response
from pydantic import BaseModel, ConfigDict, ValidationError
from sqlalchemy import delete, select, update
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from app.errors import Problem
from app.identity.oidc import digest
from app.identity.routes import actor, settings
from app.identity.schemas import Result
from app.identity.service import db_now
from app.materials import schemas, storage
from app.materials.compiler import CLO
from app.materials.models import Material, Outcome, Page, Topic
from app.materials.service import enqueue, key, missing, owned, replay, response, safe_name, validate, view
from app.runtime.models import Operation

router = APIRouter(prefix="/api/v1", tags=["Learning library"])


def success(request, data):
    # Let FastAPI validate and serialize each read against its response model.
    return {"data": data, "meta": {"request_id": request.state.request_id}}


class Name(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    display_name: str


class Metadata(Name):
    declared_format: Literal["PDF", "PPTX", "TXT", "PPT"]
    permission_confirmed: bool


@router.get("/materials", response_model=Result[schemas.Library])
def library(
    request: Request,
    offset: int = Query(0, ge=0, le=1000000),
    q: str = Query("", max_length=180),
    limit: int = Query(20, ge=1, le=50),
):
    with request.app.state.sessions.begin() as db:
        owner = actor(request, db).learner.id
        rows = db.scalars(
            select(Material)
            .where(
                Material.learner_id == owner,
                Material.deleted_at.is_(None),
                Material.display_name.icontains(q, autoescape=True),
            )
            .order_by(Material.uploaded_at.desc(), Material.id.desc())
            .offset(offset)
            .limit(limit + 1)
        ).all()
        return success(
            request,
            dict(
                items=[view(r) for r in rows[:limit]],
                more=len(rows) > limit,
                max_bytes=settings(request).upload_max_bytes,
            ),
        )


def authorize_upload(request):
    with request.app.state.sessions.begin() as db:
        return actor(request, db, mutation=True).learner.id


def accept(request, owner, meta, file):
    config = settings(request)
    client_key = key(request)
    size, checksum = validate(file, meta, config.upload_max_bytes)
    fingerprint = digest(config, meta.model_dump_json() + checksum)
    source = uuid4()
    try:
        storage.put(config, owner, source, file.file, size)
    except storage.STORAGE_ERRORS:
        raise Problem(503, "storage_unavailable", "Private storage is unavailable. Try again.", "wait", True)
    # Revalidate after transfer. Unknown commits are reconciled by the worker, never eagerly purged.
    try:
        with request.app.state.sessions.begin() as db:
            learner = actor(request, db, mutation=True).learner
            if learner.id != owner:
                raise missing()
            prior = replay(db, learner, "upload_material", client_key, fingerprint)
            if prior:
                result = response(request, prior, owned(db, owner, UUID(prior.result_reference)))
            else:
                if db.scalar(
                    select(Material.id).where(
                        Material.learner_id == owner,
                        Material.checksum == checksum,
                        Material.deleted_at.is_(None),
                    )
                ):
                    raise Problem(409, "duplicate_material", "This file is already in your library.")
                item = Material(
                    id=uuid4(),
                    learner_id=owner,
                    source_revision_id=source,
                    display_name=safe_name(meta.display_name),
                    format=meta.declared_format,
                    checksum=checksum,
                    size_bytes=size,
                    uploaded_at=db_now(db),
                    status="queued",
                )
                op = enqueue(db, learner, item, "upload_material", client_key, fingerprint)
                db.flush()
                return response(request, op, item)
    except Problem:
        cleanup(config, owner, source)
        raise
    cleanup(config, owner, source)
    return result


def cleanup(config, owner, source):
    try:
        storage.remove(config, owner, source)
    except storage.STORAGE_ERRORS:
        pass  # The worker reconciles unreferenced uploads.


@router.post(
    "/materials/uploads",
    response_model=Result[schemas.Command],
    status_code=202,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["metadata", "file"],
                        "properties": {
                            "metadata": Metadata.model_json_schema(),
                            "file": {"type": "string", "format": "binary"},
                        },
                    },
                    "encoding": {"metadata": {"contentType": "application/json"}},
                }
            },
        }
    },
)
async def upload(request: Request):
    """Send multipart file and metadata (JSON display_name, declared_format, permission_confirmed)."""
    owner = await run_in_threadpool(authorize_upload, request)
    if not request.headers.get("content-type", "").lower().startswith("multipart/form-data"):
        raise Problem(415, "unsupported_media_type", "Use multipart form data.")
    length = request.headers.get("content-length", "")
    if not length.isdecimal() or len(length) > 12 or request.headers.get("transfer-encoding"):
        raise Problem(411, "invalid_request", "A bounded upload with Content-Length is required.")
    if int(length) > settings(request).upload_max_bytes + 16384:
        raise Problem(413, "content_too_large", "Choose a smaller file.")
    async with request.form(max_files=2, max_fields=1, max_part_size=4096) as form:
        meta = form.get("metadata")
        file = form.get("file")
        if not isinstance(file, UploadFile) or not meta or len(form.multi_items()) != 2:
            raise Problem(422, "validation_failed", "Send one document and its metadata.")
        try:
            if isinstance(meta, UploadFile):
                if meta.content_type != "application/json" or (meta.size or 0) > 4096:
                    raise ValueError()
                meta = await meta.read()
            parsed = Metadata.model_validate_json(meta)
        except (ValidationError, ValueError):
            raise Problem(422, "validation_failed", "Check the document name, permission and format.")
        return await run_in_threadpool(accept, request, owner, parsed, file)


@router.get("/materials/{ident}", response_model=Result[schemas.Summary])
@router.get("/materials/{ident}/processing", response_model=Result[schemas.Summary])
def details(ident: UUID, request: Request):
    with request.app.state.sessions.begin() as db:
        return success(request, view(owned(db, actor(request, db).learner.id, ident)))


@router.get("/materials/{ident}/extracted-structures", response_model=Result[schemas.Structure])
def structure(ident: UUID, request: Request):
    with request.app.state.sessions.begin() as db:
        item = owned(db, actor(request, db).learner.id, ident)
        if not item.details:
            raise Problem(409, "state_conflict", "The preview is not available.")
        details = {
            k: v
            for k, v in item.details.items()
            if k in ("metadata", "sections", "quality", "topics", "excluded_positions")
        }
        frames = item.details.get("visual", {}).get("frames", [])
        details["missing_previews"] = [
            i
            for i in range(1, item.page_count + 1)
            if item.format != "TXT" and (i > len(frames) or not frames[i - 1])
        ]
        return success(request, {**view(item), **details})


def frame_info(item, position):
    visual = (item.details or {}).get("visual", {})
    frames = visual.get("frames", [])
    entry = frames[position - 1] if 1 <= position <= len(frames) else None
    return visual, entry


@router.get("/materials/{ident}/pages/{position}/preview", response_class=Response)
def preview(ident: UUID, position: int, request: Request):
    with request.app.state.sessions.begin() as db:
        owner = actor(request, db).learner.id
        item = owned(db, owner, ident)
        visual, entry = frame_info(item, position)
        if not entry:
            raise missing()
        preview_id = UUID(visual["id"])
    try:
        data = storage.frame(settings(request), owner, preview_id, entry)
    except storage.STORAGE_ERRORS:
        raise Problem(503, "preview_unavailable", "Preview unavailable. Try again.", "wait", True)
    with request.app.state.sessions.begin() as db:
        item = owned(db, actor(request, db).learner.id, ident)
        if frame_info(item, position)[0].get("id") != str(preview_id):
            raise missing()
    return Response(data, media_type="image/jpeg", headers={"Content-Disposition": "inline"})


@router.get("/materials/{ident}/pages/{position}", response_model=Result[schemas.Source])
def page(ident: UUID, position: int, request: Request, revision: UUID | None = None):
    with request.app.state.sessions.begin() as db:
        item = owned(db, actor(request, db).learner.id, ident)
        row = db.scalar(
            select(Page).where(
                Page.learner_id == item.learner_id,
                Page.material_id == ident,
                Page.extraction_revision_id == (revision or item.extraction_revision_id),
                Page.position == position,
            )
        )
        if not row:
            raise missing()
        visual, entry = frame_info(item, position)
        media = (
            item.details.get("media", []) if row.extraction_revision_id == item.extraction_revision_id else []
        )
        return success(
            request,
            dict(
                material_id=str(ident),
                source_revision_id=str(row.source_revision_id),
                extraction_revision_id=str(row.extraction_revision_id),
                position=position,
                quality=row.quality,
                media=media[position - 1] if position <= len(media) else [],
                preview="available" if entry else visual.get("error", "render" if visual else "legacy"),
                blocks=row.blocks,
            ),
        )


@router.patch("/materials/{ident}", response_model=Result[schemas.Summary])
def rename(ident: UUID, body: Name, request: Request):
    with request.app.state.sessions.begin() as db:
        item = owned(db, actor(request, db, mutation=True).learner.id, ident, True)
        item.display_name = safe_name(body.display_name)
        return success(request, view(item))


@router.delete("/materials/{ident}", status_code=204)
def remove(ident: UUID, request: Request, retain_summary: bool = False):
    with request.app.state.sessions.begin() as db:
        learner = actor(request, db, mutation=True).learner
        client_key = key(request)
        binding = str(ident) + (":retain" if retain_summary else "")
        if not replay(db, learner, "delete_material", client_key, binding):
            item = owned(db, learner.id, ident, True)
            scope = (Outcome.learner_id == learner.id, Outcome.material_id == ident)
            if retain_summary:
                db.execute(update(Outcome).where(*scope).values(material_id=None, source_revision_id=None))
            else:
                db.execute(delete(Outcome).where(*scope))
            item.status = "deleted"
            item.deleted_at = db_now(db)
            item.display_name = ""
            preview_id = (item.details or {}).get("visual", {}).get("id")
            item.details = {"visual": {"id": preview_id}} if preview_id else None
            item.checksum = item.failure = item.page_count = item.extraction_revision_id = None
            db.execute(delete(Topic).where(Topic.learner_id == learner.id, Topic.material_id == ident))
            db.execute(delete(Page).where(Page.learner_id == learner.id, Page.material_id == ident))
            enqueue(db, learner, item, "delete_material", client_key, binding)
        return Response(status_code=204)


@router.get("/operations/{operation_id}", response_model=Result[schemas.Command])
def operation(operation_id: UUID, request: Request):
    with request.app.state.sessions.begin() as db:
        owner = actor(request, db).learner.id
        op = db.scalar(
            select(Operation).where(
                Operation.scope_learner_id == owner,
                Operation.id == operation_id,
                Operation.owner_domain == "doc",
            )
        )
        if not op:
            raise missing()
        item = owned(db, owner, UUID(op.result_reference))
        result = response(request, op, item)
        result.status_code = 200
        return result


@router.post("/operations/{operation_id}/retry", response_model=Result[schemas.Command], status_code=202)
def retry(operation_id: UUID, request: Request):
    with request.app.state.sessions.begin() as db:
        learner = actor(request, db, mutation=True).learner
        client_key = key(request)
        prior = replay(db, learner, "retry_material", client_key, str(operation_id))
        if prior:
            return response(request, prior, owned(db, learner.id, UUID(prior.result_reference)))
        ident = db.scalar(
            select(Material.id).where(
                Material.operation_id == operation_id, Material.learner_id == learner.id
            )
        )
        if not ident:
            raise missing()
        item = owned(db, learner.id, ident, True)
        options = view(item)
        if not options["can_retry"] and not options["can_generate_preview"]:
            raise Problem(409, "state_conflict", "This document cannot be retried. Upload a replacement.")
        item.status = "queued"
        item.failure = None
        item.attempt += 1
        op = enqueue(db, learner, item, "retry_material", client_key, str(operation_id))
        db.flush()
        return response(request, op, item)


@router.get("/materials/{ident}/topics", response_model=Result[schemas.Outline])
def topics(ident: UUID, request: Request):
    with request.app.state.sessions.begin() as db:
        item = owned(db, actor(request, db).learner.id, ident)
        return success(
            request,
            dict(
                extraction_revision_id=str(item.extraction_revision_id)
                if item.extraction_revision_id
                else None,
                items=(item.details or {}).get("topics", []),
            ),
        )


@router.get("/materials/{ident}/topics/{topic_id}/clo", response_model=Result[schemas.LearningView])
def learning_object(ident: UUID, topic_id: UUID, request: Request, revision: UUID | None = None):
    with request.app.state.sessions.begin() as db:
        item = owned(db, actor(request, db).learner.id, ident)
        payload = db.scalar(
            select(Topic.payload).where(
                Topic.learner_id == item.learner_id,
                Topic.material_id == ident,
                Topic.extraction_revision_id == (revision or item.extraction_revision_id),
                Topic.topic_id == topic_id,
            )
        )
        if not payload:
            raise missing()
        try:
            clo = CLO.model_validate(payload)
        except ValidationError:
            raise Problem(409, "state_conflict", "Unsupported learning revision. Recompile the document.")
        if (
            clo.material_id != ident
            or clo.source_revision_id != item.source_revision_id
            or clo.topic_id != topic_id
            or clo.extraction_revision_id != (revision or item.extraction_revision_id)
        ):
            raise Problem(409, "state_conflict", "Learning references changed. Recompile the document.")
        return success(
            request,
            {
                **clo.model_dump(mode="json"),
                "current": clo.extraction_revision_id == item.extraction_revision_id,
            },
        )


@router.post("/materials/{ident}/recompile", response_model=Result[schemas.Command], status_code=202)
def recompile(ident: UUID, request: Request):
    with request.app.state.sessions.begin() as db:
        learner = actor(request, db, mutation=True).learner
        client_key = key(request)
        item = owned(db, learner.id, ident, True)
        prior = replay(db, learner, "recompile_material", client_key, str(ident))
        if prior:
            return response(request, prior, item)
        if not item.page_count or item.status not in ("ready", "needs_attention") or item.attempt >= 4:
            raise Problem(409, "state_conflict", "Cannot recompile this revision. Upload a replacement.")
        item.details = {**item.details, "recompile": True}
        item.status = "queued"
        item.attempt += 1
        op = enqueue(db, learner, item, "recompile_material", client_key, str(ident))
        db.flush()
        return response(request, op, item)


@router.get("/retired-outcomes", response_model=Result[schemas.History])
def retired(request: Request, offset: int = Query(0, ge=0, le=1000000)):
    with request.app.state.sessions.begin() as db:
        owner = actor(request, db).learner.id
        rows = db.scalars(
            select(Outcome)
            .where(Outcome.learner_id == owner, Outcome.material_id.is_(None))
            .order_by(Outcome.attempted_on.desc(), Outcome.id)
            .offset(offset)
            .limit(21)
        ).all()
        return success(
            request,
            dict(
                more=len(rows) > 20,
                items=[
                    dict(
                        id=str(r.id),
                        attempted_on=r.attempted_on.isoformat(),
                        kind=r.kind,
                        score=r.score,
                        scorable=r.scorable,
                        skipped=r.skipped,
                        uncertain=r.uncertain,
                        invalidated=r.invalidated,
                    )
                    for r in rows[:20]
                ],
            ),
        )


@router.delete("/retired-outcomes/{ident}", status_code=204)
def erase_retired(ident: UUID, request: Request):
    with request.app.state.sessions.begin() as db:
        owner = actor(request, db, mutation=True).learner.id
        if not db.execute(
            delete(Outcome).where(
                Outcome.id == ident, Outcome.learner_id == owner, Outcome.material_id.is_(None)
            )
        ).rowcount:
            raise missing()
        return Response(status_code=204)
