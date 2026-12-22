"""Claim-bound material work. Validate current access before reading and before publication."""

import json
import logging
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID, uuid4

from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session

from app.identity.service import db_now, set_owner
from app.materials import storage, visual
from app.materials.compiler import compile_topics
from app.materials.models import Material, Page, Topic
from app.runtime.models import Job


@dataclass(frozen=True)
class Task:
    owner: UUID
    source: UUID
    format: str
    size: int
    checksum: str | None
    purge: bool
    preview_id: str | None = None


def current(db: Session, job: Job):
    owner = job.scope_learner_id
    set_owner(db, owner)
    if job.stage_kind != "purge" and not db.scalar(text("SELECT doc.allowed(:owner)"), {"owner": owner}):
        return None
    item = db.scalar(
        select(Material)
        .where(
            Material.id == UUID(job.origin_key),
            Material.learner_id == owner,
            Material.operation_id == job.operation_id,
            Material.attempt == int(job.intended_revision),
        )
        .with_for_update()
    )
    if not item or (item.deleted_at is not None) != (job.stage_kind == "purge"):
        return None
    if job.stage_kind == "compile" and item.status not in ("queued", "processing"):
        return None
    return item


def start(db, job):
    item = current(db, job)
    if not item:
        return False
    if job.stage_kind == "compile":
        item.status = "processing"
    return True


def exhausted(db, job):
    item = current(db, job)
    if item and not item.deleted_at:
        if item.page_count:
            item.status = "needs_attention"
            item.details = {**item.details, "recompile": False, "revision_error": "interrupted"}
            return
        item.status = "failed"
        item.failure = "interrupted"


def prepare(db, job):
    item = current(db, job)
    if item:
        return Task(
            item.learner_id,
            item.source_revision_id,
            item.format,
            item.size_bytes,
            item.checksum,
            bool(item.deleted_at),
            (item.details or {}).get("visual", {}).get("id"),
        )


def run(config, task: Task):
    try:
        if task.purge:
            if task.preview_id:
                storage.remove(config, task.owner, UUID(task.preview_id))
            storage.remove(config, task.owner, task.source)
            return {"purged": True}
        with TemporaryDirectory() as directory:
            path = Path(directory) / "source"
            storage.download(config, task.owner, task.source, path, task.size, task.checksum)
            if task.format == "PPT":
                # Reject unrelated compound files before invoking the forced Impress filter.
                import mmap

                with (
                    path.open("rb") as stream,
                    mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data,
                ):
                    if data.find("EncryptedPackage".encode("utf-16-le")) >= 0:
                        return {"failure": "protected"}
                    if data.find("PowerPoint Document".encode("utf-16-le")) < 0:
                        return {"failure": "corrupt"}
                folder = path.parent / "legacy"
                folder.mkdir()
                path.rename(folder / "source.ppt")
                converted = folder / "source.pptx"
                if visual.convert(folder) or converted.is_symlink() or not converted.is_file():
                    return {"failure": "corrupt"}
                converted.rename(path)
            with (Path(directory) / "result").open("w+b") as output:
                proc = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        "-B",
                        str(Path(__file__).with_name("parser.py")),
                        str(path),
                        task.format,
                    ],
                    env={"LANG": "C.UTF-8"},
                    cwd=directory,
                    stdin=subprocess.DEVNULL,
                    stdout=output,
                    stderr=subprocess.DEVNULL,
                    timeout=23,
                )
                if proc.returncode:
                    return {"failure": "limit"} if proc.returncode < 0 else {"retry": True}
                output.seek(0)
                result = json.load(output)
            if result.get("pages") and task.format != "TXT":
                original = folder / "source.ppt" if task.format == "PPT" else path
                result["visual"] = visual.build(config, task, original, result)
            return result
    except subprocess.TimeoutExpired:
        return {"failure": "limit"}
    except (*storage.STORAGE_ERRORS, ValueError):
        return {"retry": True}


def publish(db, job, result):
    item = current(db, job)
    if not item:
        return "revoked"
    if not result or result.get("retry"):
        raise OSError("Transient processing failure")
    if item.deleted_at:
        if not result.get("purged"):
            raise OSError()
        item.purged_at = db_now(db)
        item.details = None
        return "succeeded"
    if "failure" in result:
        if item.page_count:
            item.details = {**item.details, "recompile": False, "revision_error": result["failure"]}
            item.status = "needs_attention"
            return "needs_attention"
        item.failure = result["failure"]
        item.status = "failed"
        return "failed"
    pages = result["pages"]
    if not pages or [page["position"] for page in pages] != list(range(1, len(pages) + 1)):
        raise ValueError("Invalid page order")
    if item.page_count and not item.details.get("recompile"):
        # Backfill only the visual rendition. Keep existing page and block references stable.
        details = dict(item.details)
        if item.page_count != len(pages):
            details["visual"] = {"error": "count"}
        else:
            details["visual"] = result["visual"]
            details["media"] = [p["media"] for p in pages]
        item.details = details
        frames = details["visual"].get("frames", [])
        complete = (
            details.get("topics")
            and not details.get("excluded_positions")
            and all(t["quality"] == "text" for t in details["topics"])
            and len(frames) == item.page_count
            and all(frames)
            and all(q == "text" for q in details["quality"])
        )
        item.status = "ready" if complete else "needs_attention"
        return "succeeded" if complete else "needs_attention"
    revision = uuid4()
    item.extraction_revision_id = revision
    item.page_count = len(pages)
    item.details = {
        "metadata": result["metadata"],
        "sections": result["sections"],
        "quality": [p["quality"] for p in pages],
        "visual": result.get("visual", {}),
        "media": [p.pop("media", []) for p in pages],
    }
    topics = list(compile_topics(item, revision, result, db_now(db)))
    item.details["topics"] = [
        dict(
            topic_id=str(t.topic_id),
            title=t.title,
            position=t.evidence[0].position,
            quality=t.quality,
            description=t.evidence[0].text[:180],
            title_origin=t.title_origin,
            content_revision=t.content_revision,
        )
        for t in topics
    ]
    evidence = {str(e.reference_id) for t in topics for e in t.evidence}
    excluded = set()
    for p in pages:
        for b in p["blocks"]:
            b["learning_use"] = "evidence" if b["reference_id"] in evidence else "source_only"
            if (
                b["learning_use"] == "source_only"
                and b["kind"] in ("paragraph", "list")
                and len(b["text"].split()) >= 4
            ):
                excluded.add(p["position"])
                b.setdefault("warning", "No independent claim identified. Read this passage in context.")
    item.details["excluded_positions"] = sorted(excluded)
    frames = item.details["visual"].get("frames", [])
    item.status = (
        "ready"
        if topics
        and not excluded
        and all(t.quality == "text" for t in topics)
        and (item.format == "TXT" or len(frames) == len(pages) and all(frames))
        and all(p["quality"] == "text" for p in pages)
        else "needs_attention"
    )
    for page in pages:
        db.add(
            Page(
                learner_id=item.learner_id,
                material_id=item.id,
                source_revision_id=item.source_revision_id,
                extraction_revision_id=revision,
                **page,
            )
        )
    db.flush()
    for t in topics:
        db.add(
            Topic(
                learner_id=item.learner_id,
                material_id=item.id,
                source_revision_id=item.source_revision_id,
                extraction_revision_id=revision,
                topic_id=t.topic_id,
                position=t.evidence[0].position,
                payload=t.model_dump(mode="json"),
            )
        )
    db.flush()
    return "succeeded" if item.status == "ready" else "needs_attention"


_next_scan = 0.0
_cursor = None


def reconcile(sessions, config):
    """Bounded orphan sweep for interrupted PUTs and previously failed purges."""
    global _next_scan, _cursor
    if time.monotonic() < _next_scan:
        return
    _next_scan = time.monotonic() + 60
    try:
        options = {"ContinuationToken": _cursor} if _cursor else {}
        listing = storage.client(config).list_objects_v2(
            Bucket=storage.BUCKET, Prefix="private/", MaxKeys=50, **options
        )
        _cursor = listing.get("NextContinuationToken")
        for obj in listing.get("Contents", []):
            if obj["LastModified"] > datetime.now(timezone.utc) - timedelta(hours=1):
                continue
            _, owner, source = obj["Key"].split("/")
            owner, source = UUID(owner), UUID(source)
            with sessions.begin() as db:
                set_owner(db, owner)
                live = db.scalar(
                    select(Material.id).where(
                        Material.learner_id == owner,
                        or_(
                            Material.source_revision_id == source,
                            Material.details["visual"]["id"].astext == str(source),
                        ),
                        Material.deleted_at.is_(None),
                    )
                )
            if not live:
                storage.remove(config, owner, source)
    except (*storage.STORAGE_ERRORS, ValueError):
        logging.warning('{"event":"object_reconciliation_deferred"}')
