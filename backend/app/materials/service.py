import hashlib
import unicodedata
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import Problem
from app.identity.service import db_now, instant
from app.materials.models import Material
from app.runtime.models import Job, Operation

MIME = {
    "TXT": "text/plain",
    "PPT": "application/vnd.ms-powerpoint",
    "PDF": "application/pdf",
    "PPTX": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}
MESSAGES = {
    "encoding": "Save non-empty plain text as UTF-8 and upload again.",
    "corrupt": "The document could not be read. Export a fresh PDF or PPTX and upload it again.",
    "protected": "Password-protected files cannot be read. Upload an unlocked copy.",
    "active": "This document contains unsupported active or embedded content. Export a plain copy.",
    "limit": "This document exceeds processing limits. Split it into smaller files.",
    "interrupted": "Processing was interrupted. Retry this document or upload a new copy.",
}


def missing():
    return Problem(404, "resource_not_found", "Material unavailable.")


def owned(db: Session, owner: UUID, ident: UUID, lock=False) -> Material:
    query = select(Material).where(
        Material.id == ident, Material.learner_id == owner, Material.deleted_at.is_(None)
    )
    item = db.scalar(query.with_for_update() if lock else query)
    if not item:
        raise missing()
    return item


def key(request):
    raw = request.headers.get("idempotency-key", "")
    try:
        value = UUID(raw[1:-1])
        if not value.int or raw != f'"{value}"':
            raise ValueError()
        return str(value)
    except ValueError:
        raise Problem(400, "invalid_request", "Use a quoted UUID for Idempotency-Key.")


def safe_name(value: str):
    name = unicodedata.normalize("NFKC", value).strip()
    if (
        not 1 <= len(name) <= 180
        or name.startswith(".")
        or ".." in name
        or any(c in '/\\:*?"<>|%' or unicodedata.category(c).startswith("C") for c in name)
    ):
        raise Problem(422, "validation_failed", "Use a simple filename without paths or special characters.")
    return name


def validate(file, meta, limit):
    if not meta.permission_confirmed:
        raise Problem(403, "action_forbidden", "Confirm that you may upload this file.")
    fmt = meta.declared_format
    for value in (meta.display_name, file.filename or ""):
        if not safe_name(value).lower().endswith("." + fmt.lower()):
            raise Problem(
                415, "unsupported_media_type", "Choose PDF, PPT, PPTX or TXT with its original extension."
            )
    if file.content_type != MIME[fmt]:
        raise Problem(415, "unsupported_media_type", "The file type does not match its extension.")
    digest = hashlib.sha256()
    stream = file.file
    prefix = stream.read(8)
    if not prefix:
        raise Problem(422, "validation_failed", "This file is empty.")
    if fmt != "PPT" and prefix.startswith(b"\xd0\xcf\x11\xe0"):
        raise Problem(422, "validation_failed", "Unlock the presentation or export it as a new PPTX.")
    signatures = {"PDF": b"%PDF-", "PPTX": b"PK\x03\x04", "PPT": bytes.fromhex("d0cf11e0a1b11ae1")}
    if (fmt == "TXT" and (prefix.startswith(tuple(signatures.values())) or b"\0" in prefix)) or (
        fmt != "TXT" and not prefix.startswith(signatures[fmt])
    ):
        raise Problem(415, "unsupported_media_type", "The file signature does not match the selected format.")
    stream.seek(0)
    size = 0
    while chunk := stream.read(65536):
        size += len(chunk)
        if size > limit:
            raise Problem(413, "content_too_large", "Choose a smaller file.")
        digest.update(chunk)
    stream.seek(0)
    return size, digest.hexdigest()


def view(item):
    visual = (item.details or {}).get("visual", {})
    review_reason = None
    message = MESSAGES.get(item.failure)
    if item.failure == "interrupted" and item.attempt >= 4:
        message = "Retry limit reached. Delete this entry and upload a fresh copy."
    if item.status == "needs_attention" and item.details:
        quality = item.details["quality"]
        review = [str(i) for i, q in enumerate(quality, 1) if q not in ("text", "visuals_excluded")]
        unit = {"PDF": "Pages", "TXT": "Paragraphs"}.get(item.format, "Slides")
        if all(q in ("no_text", "image_only", "unreadable") for q in quality):
            review_reason = "no_text"
            message = "No readable text was found. Upload a text-based export or use a transcript. Scans require OCR before upload."
        elif review:
            review_reason = "partial"
            positions = ", ".join(review[:10]) + ("…" if len(review) > 10 else "")
            message = f"Text is missing or uncertain on the following sources. {unit} · {positions}. Select a marked source for details."
        elif (
            item.details.get("excluded_positions")
            or any(t["quality"] == "partial" for t in item.details.get("topics", []))
            and "visuals_excluded" not in quality
        ):
            review_reason = "partial"
            positions = ", ".join(map(str, item.details.get("excluded_positions", [])[:10]))
            message = "Some passages are available for reading only. Check the original before studying." + (
                f" {unit} · {positions}." if positions else ""
            )
        elif "visuals_excluded" in quality:
            review_reason = "visuals"
            message = (
                "Text was extracted. Review the marked visuals for information that is absent from the text."
            )
        else:
            review_reason = "preview"
            message = "Text was extracted."
        if item.details.get("revision_error"):
            review_reason = "partial"
            message = "Recompilation failed. The previous revision remains available. " + MESSAGES.get(
                item.details["revision_error"], "Try a new copy."
            )
        elif "topics" not in item.details:
            review_reason = "partial"
            message = "Recompile this earlier upload to create learning topics."
        elif not item.details.get("topics") and review_reason != "no_text":
            if review_reason == "preview":
                review_reason = "partial"
            message += " No independent topic could be verified. Upload fuller explanatory text."
        if visual and (not visual.get("frames") or not all(visual["frames"])):
            message += " One or more visual previews are unavailable."
    return dict(
        material_id=str(item.id),
        display_name=item.display_name,
        format=item.format,
        uploaded_at=instant(item.uploaded_at),
        status=item.status,
        review_reason=review_reason,
        page_count=item.page_count,
        size_bytes=item.size_bytes,
        source_revision_id=str(item.source_revision_id),
        operation_id=str(item.operation_id),
        extraction_revision_id=str(item.extraction_revision_id) if item.extraction_revision_id else None,
        message=message,
        can_recompile=bool(
            item.page_count and item.status in ("ready", "needs_attention") and item.attempt < 4
        ),
        can_retry=item.failure == "interrupted" and item.attempt < 4,
        can_generate_preview=bool(
            item.page_count
            and item.status in ("ready", "needs_attention")
            and item.attempt < 4
            and item.format != "TXT"
            and not visual.get("id")
        ),
    )


def replay(db, learner, action, client_key, fingerprint):
    op = db.scalar(
        select(Operation).where(
            Operation.scope_key == learner.fence_key,
            Operation.scope_learner_id == learner.id,
            Operation.action_kind == action,
            Operation.client_key == client_key,
        )
    )
    if op and op.input_binding != fingerprint:
        raise Problem(409, "idempotency_conflict", "This key belongs to a different command.")
    return op


def enqueue(db, learner, item, action, client_key, fingerprint):
    now = db_now(db)
    stage = "purge" if action == "delete_material" else "compile"
    op = Operation(
        id=uuid4(),
        scope_kind="learner",
        scope_learner_id=learner.id,
        scope_key=learner.fence_key,
        action_kind=action,
        client_key=client_key,
        input_binding=fingerprint,
        owner_domain="doc",
        created_at=now,
        result_reference=str(item.id),
    )
    db.add(op)
    db.flush()
    item.operation_id = op.id
    db.add(
        Job(
            scope_kind="learner",
            scope_learner_id=learner.id,
            operation_id=op.id,
            origin_key=str(item.id),
            stage_kind=stage,
            intended_revision=str(item.attempt or 1),
            queue_class="materials",
            due_at=now,
            created_at=now,
        )
    )
    db.add(item)
    return op


def response(request, op, item):
    from app.identity.routes import success
    from app.materials.schemas import Command

    data = dict(
        operation_id=str(op.id),
        operation_state=op.state,
        created_at=instant(op.created_at),
        result_ref=f"/api/v1/materials/{item.id}",
        material=view(item),
    )
    result = success(request, Command.model_validate(data).model_dump(mode="json"))
    result.status_code = 202
    result.headers["Location"] = f"/api/v1/operations/{op.id}"
    return result
