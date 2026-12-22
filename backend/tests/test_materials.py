import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from io import BytesIO
from pathlib import Path
from uuid import UUID, uuid4

import httpx
import pytest
from PIL import Image
from samples import pdf, slides
from sqlalchemy import select, text
from sqlalchemy.engine import make_url
from test_identity import authorize, credentials

from app.config import WorkerSettings
from app.db import database
from app.identity.service import db_now
from app.materials import pipeline, storage, visual
from app.materials.models import Page
from app.materials.service import MIME
from app.runtime import worker
from app.runtime.models import Claim, Job

ROOT = "/api/v1/materials"


@pytest.fixture(scope="module", autouse=True)
def private_test_bucket(app):
    bucket = "test-" + uuid4().hex
    s3 = storage.client(app.state.settings)
    s3.create_bucket(Bucket=bucket)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(storage, "BUCKET", bucket)
        yield
    for obj in s3.list_objects_v2(Bucket=bucket).get("Contents", []):
        s3.delete_object(Bucket=bucket, Key=obj["Key"])
    s3.delete_bucket(Bucket=bucket)


@pytest.fixture
def runner(app):
    url = make_url(app.state.settings.database_url.get_secret_value())
    url = url.set(username="teacher_worker", password=os.environ["WORKER_DB_PASSWORD"])
    config = WorkerSettings(database_url=url.render_as_string(hide_password=False))
    engine, sessions = database(config)
    yield sessions, config
    engine.dispose()


def claim(runner):
    sessions, config = runner
    with sessions.begin() as db:
        ticket = worker.acquire(db, config, "compiler-test")
        assert ticket
        return ticket


def process(runner):
    worker.run_ticket(*runner, claim(runner))


def proof(user):
    return {"X-CSRF-Token": user["csrf_token"], "Idempotency-Key": f'"{uuid4()}"'}


def upload(client, user, data, name="lesson.pdf", mime=None, headers=None, permission=True):
    fmt = name.split(".")[-1].upper()
    meta = dict(display_name=name, declared_format=fmt, permission_confirmed=permission)
    return client.post(
        ROOT + "/uploads",
        headers=headers or proof(user),
        data={"metadata": json.dumps(meta)},
        files={"file": (name, data, mime or MIME[fmt])},
    )


def test_unauthenticated(client):
    path = ROOT + "/" + str(uuid4())
    for r in (
        client.get(ROOT),
        client.get(path),
        client.delete(path),
        client.post(ROOT + "/uploads"),
        client.get(path + "/pages/1"),
        client.get(path + "/pages/1/preview"),
    ):
        assert r.status_code == 401


@pytest.mark.parametrize("fmt", ["pdf", "pptx"])
def test_visual_order(client, runner, fmt):
    user = authorize(client, credentials())
    source = slides(visual=True) if fmt == "pptx" else pdf(visual=True)
    item = upload(client, user, source, "visual." + fmt).json()["data"]["material"]
    path = ROOT + "/" + item["material_id"]
    process(runner)
    detail = client.get(path).json()["data"]
    assert detail["status"] == "needs_attention" and detail["review_reason"] == "visuals"
    for i in (1, 2):
        page = path + f"/pages/{i}"
        info = client.get(page).json()["data"]
        assert info["preview"] == "available" and info["quality"] == "visuals_excluded", info
        assert any(b["text"].endswith(f"example {i}") for b in info["blocks"])
        if fmt == "pptx":
            assert [m["kind"] for m in info["media"]] == ["image", "drawing", "chart"]
            assert all(m["position"] == i and m["reference_id"] for m in info["media"])
        with Image.open(BytesIO(client.get(page + "/preview").content)) as image:
            ratio = 4 / 3 if fmt == "pptx" else 5 / 6
            assert abs(image.width / image.height - ratio) < 0.005
            r, _, b = image.resize((100, 100)).getpixel((85 if fmt == "pptx" else 80, 42))
            assert (r > 190 and b < 60) if i == 1 else (b > 190 and r < 60)


@pytest.mark.parametrize("reason", ["conversion", "timeout"])
def test_visual_failure_and_regeneration(client, runner, monkeypatch, reason):
    user = authorize(client, credentials())
    item = upload(client, user, slides(), "presentation.pptx").json()["data"]["material"]
    path = ROOT + "/" + item["material_id"]

    def stop(*args):
        if reason == "timeout":
            raise subprocess.TimeoutExpired("office", 32)
        return 1

    with monkeypatch.context() as patch:
        patch.setattr(visual, "invoke", stop)
        process(runner)
    before = client.get(path + "/pages/1").json()["data"]
    assert before["blocks"] and before["preview"] == reason
    assert client.get(path).json()["data"]["can_generate_preview"]
    assert client.get(path).json()["data"]["review_reason"] == "preview"
    assert client.get(path + "/pages/1/preview").status_code == 404
    assert (
        client.post("/api/v1/operations/" + item["operation_id"] + "/retry", headers=proof(user)).status_code
        == 202
    )
    process(runner)
    after = client.get(path + "/pages/1").json()["data"]
    assert after["blocks"] == before["blocks"] and after["preview"] == "available"


@pytest.mark.parametrize("mode", ["office", "render", "parser"])
def test_converter_sandbox(tmp_path, mode):
    child = Path(visual.__file__).with_name("visual_child.py")
    if mode == "parser":
        child = child.with_name("parser.py")
    if mode == "office":
        with pytest.raises(subprocess.TimeoutExpired):
            visual.invoke(tmp_path, "office", subprocess.DEVNULL, 0.001)
    script = """
import socket,runpy,sys
restrict=runpy.run_path(sys.argv[1])["restrict"]
if sys.argv[2]=="parser":
    restrict()
else:
    restrict(sys.argv[2]=="office")
for attempt in [lambda:socket.socket(socket.AF_INET), lambda:socket.socket(socket.AF_INET6),
                lambda:open("/proc/1/environ","rb"), lambda:open("/srv/backend/pyproject.toml"),
                lambda:open("../outside","w")]:
    try:
        attempt()
    except PermissionError:
        continue
    raise AssertionError("sandbox boundary not enforced")
"""
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", script, str(child), mode],
        check=True,
        cwd=tmp_path,
        env={},
        timeout=10,
    )


def test_validation(client, monkeypatch):
    user = authorize(client, credentials())
    for name, data, mime, status in [
        ("notes.txt", pdf(), None, 415),
        ("evil.pdf", b"fake", None, 415),
        ("empty.pdf", b"", None, 422),
        ("../notes.pdf", pdf(), None, 422),
        ("lesson.pdf", pdf(), "text/html", 415),
        ("renamed.pptx", pdf(), None, 415),
        ("locked.pptx", b"\xd0\xcf\x11\xe0", None, 422),
    ]:
        assert upload(client, user, data, name, mime).status_code == status
    assert upload(client, user, pdf(), permission=False).status_code == 403
    assert upload(client, user, pdf(), headers={"X-CSRF-Token": "wrong"}).status_code == 403
    monkeypatch.setattr(client.app.state.settings, "upload_max_bytes", 20)
    assert upload(client, user, pdf()).status_code == 413
    assert client.get(ROOT).json()["data"]["items"] == []


def test_image_only_slide_preserves_visual(client, runner):
    user = authorize(client, credentials())
    item = upload(client, user, slides(True, True), "diagram.pptx").json()["data"]["material"]
    process(runner)
    path = ROOT + "/" + item["material_id"]
    assert client.get(path).json()["data"]["status"] == "needs_attention"
    info = client.get(path + "/pages/2").json()["data"]
    assert not info["blocks"] and info["quality"] == "image_only"
    assert info["media"][0]["kind"] == "image" and info["media"][0]["position"] == 2
    assert client.get(path + "/pages/2/preview").status_code == 200


@pytest.mark.parametrize(
    "kind,make,expected", [("pdf", pdf, "Physics example 2"), ("pptx", slides, "Plant example 2")]
)
def test_compile_and_delete(client, runner, kind, make, expected):
    user = authorize(client, credentials())
    data = make()
    headers = proof(user)
    name = "lesson." + kind
    r = upload(client, user, data, name, headers=headers)
    assert r.status_code == 202, r.text
    item = r.json()["data"]["material"]
    assert "private/" not in r.text and item["status"] == "queued"
    path = ROOT + "/" + item["material_id"]
    assert upload(client, user, data, name, headers=headers).json()["data"]["material"] == item
    assert upload(client, user, data, name).status_code == 409
    assert len(client.get(ROOT + "?limit=1").json()["data"]["items"]) == 1
    ticket = claim(runner)
    assert client.get(path + "/processing").json()["data"]["status"] == "processing"
    worker.run_ticket(*runner, ticket)
    with pytest.raises(worker.LeaseLost):
        worker.run_ticket(*runner, ticket)
    status = client.get(path).json()["data"]
    assert status["status"] == "ready", status
    assert status["review_reason"] is None
    structure = client.get(path + "/extracted-structures").json()["data"]
    assert structure["page_count"] == 2 and structure["sections"][0]["verified"] is False
    assert structure["metadata"]["title"] in ("Mechanics", "Plants")
    page = client.get(path + "/pages/2").json()["data"]
    assert page["preview"] == "available"
    image = client.get(path + "/pages/2/preview")
    assert image.status_code == 200 and image.content.startswith(b"\xff\xd8")
    assert image.headers["cache-control"] == "no-store"
    assert client.get(path + "/pages/0/preview").status_code == 404
    assert page["source_revision_id"] == item["source_revision_id"]
    assert all(b["position"] == 2 and b["reference_id"] for b in page["blocks"])
    assert expected in [b["text"] for b in page["blocks"]]
    assert any(b["kind"] == "list" for b in page["blocks"])
    if kind == "pptx":
        assert any(b.get("rows", [[]])[-1][0] == "Leaf" for b in page["blocks"] if b["kind"] == "table")
    else:
        assert any(b["rows"][-1][0] == "Speed" for b in page["blocks"] if b["kind"] == "table")
    config = runner[1]
    obj = storage.key(UUID(user["learner_id"]), UUID(item["source_revision_id"]))
    s3 = storage.client(config)
    prefix = f"private/{UUID(user['learner_id']).hex}/"
    keys = [o["Key"] for o in s3.list_objects_v2(Bucket=storage.BUCKET, Prefix=prefix)["Contents"]]
    assert len(keys) == 2 and obj in keys
    for stored in keys:
        assert httpx.get(f"{config.object_endpoint}/{storage.BUCKET}/{stored}").status_code == 403
    assert client.delete(path, headers=proof(user)).status_code == 204
    assert client.get(path + "/pages/2").status_code == 404
    assert client.get(path + "/pages/2/preview").status_code == 404
    process(runner)
    assert s3.list_objects_v2(Bucket=storage.BUCKET, Prefix=prefix)["KeyCount"] == 0
    with pytest.raises(storage.ClientError) as error:
        storage.client(config).head_object(Bucket=storage.BUCKET, Key=obj)
    assert error.value.response["ResponseMetadata"]["HTTPStatusCode"] == 404


def test_orphan_reconciliation(client, runner, monkeypatch):
    user = authorize(client, credentials())
    item = upload(client, user, pdf()).json()["data"]["material"]
    process(runner)
    owner = UUID(user["learner_id"])
    source = UUID(item["source_revision_id"])
    orphan = uuid4()
    config = runner[1]
    storage.put(config, owner, orphan, BytesIO(b"unused"), 6)

    class Later(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz) + timedelta(hours=2)

    monkeypatch.setattr(pipeline, "datetime", Later)
    monkeypatch.setattr(pipeline, "_next_scan", 0)
    pipeline.reconcile(*runner)
    listing = storage.client(config).list_objects_v2(Bucket=storage.BUCKET, Prefix=f"private/{owner.hex}/")
    keys = [obj["Key"] for obj in listing["Contents"]]
    assert len(keys) == 2 and storage.key(owner, source) in keys and storage.key(owner, orphan) not in keys
    assert client.get(ROOT + "/" + item["material_id"] + "/pages/1/preview").status_code == 200


def test_isolation(client, runner, app):
    owner = authorize(client, credentials())
    item = upload(client, owner, pdf()).json()["data"]["material"]
    path = ROOT + "/" + item["material_id"]
    process(runner)
    other = authorize(client, credentials())
    assert client.get(ROOT).json()["data"]["items"] == []
    for suffix in ("", "/pages/1", "/pages/1/preview", "/processing", "/extracted-structures", "/topics"):
        assert client.get(path + suffix).status_code == 404
    assert client.delete(path, headers=proof(other)).status_code == 404
    assert client.patch(path, headers=proof(other), json={"display_name": "Other"}).status_code == 404
    assert (
        client.post("/api/v1/operations/" + item["operation_id"] + "/retry", headers=proof(other)).status_code
        == 404
    )
    with app.state.sessions.begin() as db:
        db.execute(text("SET LOCAL ROLE teacher_api"))
        db.execute(text("SELECT set_config('teacher.learner',:id,true)"), {"id": other["learner_id"]})
        assert not db.scalar(text("SELECT count(*) FROM doc.materials"))
        assert not db.scalar(text("SELECT count(*) FROM doc.pages"))
        assert not db.scalar(text("SELECT count(*) FROM doc.topics"))
        assert not db.scalar(text("SELECT count(*) FROM doc.outcomes"))


@pytest.mark.parametrize(
    "data,status",
    [
        (b"%PDF-broken", "failed"),
        (pdf(locked=True), "failed"),
        (pdf(blank=True), "needs_attention"),
        (pdf(empty=True), "needs_attention"),
    ],
)
def test_extraction_limits(client, runner, data, status):
    user = authorize(client, credentials())
    item = upload(client, user, data).json()["data"]["material"]
    path = ROOT + "/" + item["material_id"]
    process(runner)
    result = client.get(path).json()["data"]
    assert result["status"] == status and not result["can_retry"]
    if status == "needs_attention":
        assert client.get(path + "/pages/2").json()["data"]["quality"] == "no_text"
        if client.get(path + "/pages/1").json()["data"]["quality"] == "no_text":
            assert result["review_reason"] == "no_text"
            assert "No readable text" in result["message"]
        else:
            assert result["review_reason"] == "partial"
    else:
        assert result["review_reason"] is None
        assert result["message"] and client.get(path + "/pages/1").status_code == 404


def test_interruption_retry_and_fencing(client, runner, app, monkeypatch):
    user = authorize(client, credentials())
    item = upload(client, user, pdf()).json()["data"]["material"]
    path = ROOT + "/" + item["material_id"]
    # A separate process commits a real lease then exits abruptly without releasing it.
    interrupted = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import os
from app.config import WorkerSettings
from app.db import database
from app.runtime.worker import acquire
c=WorkerSettings()
with database(c)[1].begin() as db:
    ticket=acquire(db,c,"interrupted-worker")
    assert ticket
print(ticket[0],ticket[1],flush=True)
os._exit(17)
""",
        ],
        env={**os.environ, "DATABASE_URL": runner[1].database_url.get_secret_value()},
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert interrupted.returncode == 17
    job_id, claim_id = interrupted.stdout.strip().split()
    old = (UUID(job_id), UUID(claim_id), "interrupted-worker")
    with app.state.sessions.begin() as db:
        lease = db.get(Claim, old[1])
        lease.acquired_at -= timedelta(minutes=3)
        lease.expires_at = db_now(db) - timedelta(seconds=1)
    recovered = claim(runner)
    with pytest.raises(worker.LeaseLost):
        worker.run_ticket(*runner, old)
    with monkeypatch.context() as patch:

        def outage(*args):
            raise OSError()

        patch.setattr(storage, "download", outage)
        worker.run_ticket(*runner, recovered)
        with app.state.sessions.begin() as db:
            job = db.get(Job, old[0])
            assert job.state == "retry_waiting"
            job.due_at = db_now(db)
        process(runner)
    assert client.get(path).json()["data"]["can_retry"]
    endpoint = "/api/v1/operations/" + item["operation_id"] + "/retry"
    h = proof(user)
    first = client.post(endpoint, headers=h)
    assert first.status_code == 202
    assert client.post(endpoint, headers=h).json()["data"] == first.json()["data"]
    process(runner)
    assert client.get(path).json()["data"]["status"] == "ready"
    with app.state.sessions.begin() as db:
        assert len(db.scalars(select(Page).where(Page.material_id == item["material_id"])).all()) == 2


def test_delete_during_processing(client, runner, app):
    user = authorize(client, credentials())
    item = upload(client, user, pdf()).json()["data"]["material"]
    path = ROOT + "/" + item["material_id"]
    ticket = claim(runner)
    sessions, config = runner
    with sessions.begin() as db:
        task = pipeline.prepare(db, worker.checked(db, ticket)[0])
    result = pipeline.run(config, task)
    assert result["pages"]
    assert client.delete(path, headers=proof(user)).status_code == 204
    with sessions.begin() as db:
        worker.execute(db, config, ticket, result)
    with app.state.sessions.begin() as db:
        assert not db.scalar(select(Page.id).where(Page.material_id == item["material_id"]))
    process(runner)
    assert client.get(path).status_code == 404


def test_storage_outage_and_corrupt_deck(client, runner, monkeypatch):
    user = authorize(client, credentials())

    def unavailable(*args):
        raise OSError()

    with monkeypatch.context() as patch:
        patch.setattr(storage, "put", unavailable)
        assert upload(client, user, pdf()).status_code == 503
    assert client.get(ROOT).json()["data"]["items"] == []
    item = upload(client, user, b"PK\x03\x04invalid", "broken.pptx").json()["data"]["material"]
    process(runner)
    assert client.get(ROOT + "/" + item["material_id"]).json()["data"]["status"] == "failed"


@pytest.mark.parametrize("fmt", ["txt", "ppt"])
def test_revision_contract(client, runner, tmp_path, fmt):
    data = "# Motion\n\nSpeed is distance per unit time.\n\nPrerequisite: Distance\n\nExample: A car moves.".encode()
    if fmt == "ppt":
        data = legacy(tmp_path, slides())
    user = authorize(client, credentials())
    item = upload(client, user, data, "course." + fmt).json()["data"]["material"]
    path = ROOT + "/" + item["material_id"]
    process(runner)
    listing = client.get(path + "/topics").json()["data"]
    assert listing["items"], client.get(path).text
    key = listing["items"][0]["topic_id"]
    url = path + "/topics/" + key + "/clo"
    old = client.get(url).json()["data"]
    assert len(old["assessment_blueprint"]) >= 3
    if fmt == "txt":
        assert old["prerequisites"][0]["name"] == "Distance"
        assert old["concepts"][0]["definition"] == "distance per unit time."
        assert old["evidence"][0]["position"] == 2
    else:
        assert client.get(path + "/pages/2/preview").status_code == 200
        assert "Plant example 2" in client.get(path + "/pages/2").text
    assert client.post(path + "/recompile", headers=proof(user)).status_code == 202
    process(runner)
    new = client.get(url).json()["data"]
    assert old["clo_id"] != new["clo_id"]
    historical = url + "?revision=" + old["extraction_revision_id"]
    assert client.get(historical).json()["data"] == {**old, "current": False}
    other = authorize(client, credentials())
    assert client.get(url).status_code == 404
    assert client.get(historical).status_code == 404
    assert client.post(path + "/recompile", headers=proof(other)).status_code == 404


@pytest.mark.parametrize("data", [b"\xff", b"   ", b"\x00abc", b"PK\x03\x04"])
def test_invalid_text(client, runner, data):
    user = authorize(client, credentials())
    res = upload(client, user, data, "notes.txt")
    if res.status_code == 202:
        process(runner)
        assert client.get(res.json()["data"]["result_ref"]).json()["data"]["status"] == "failed"
    else:
        assert res.status_code == 415


def legacy(tmp_path, deck):
    src = tmp_path / "course.pptx"
    src.write_bytes(deck)
    subprocess.run(
        [
            "libreoffice",
            f"-env:UserInstallation={(tmp_path / 'profile').as_uri()}",
            "--headless",
            "--convert-to",
            "ppt",
            "--outdir",
            str(tmp_path),
            str(src),
        ],
        check=True,
        timeout=30,
    )
    data = src.with_suffix(".ppt").read_bytes()
    assert data.startswith(bytes.fromhex("d0cf11e0"))
    return data


@pytest.mark.parametrize("fmt", ["ppt", "pptx"])
@pytest.mark.parametrize("case", ["columns", "caption", "visual_only", "corrupt"])
def test_presentation_corpus(client, runner, tmp_path, fmt, case):
    from pptx import Presentation
    from pptx.util import Inches

    deck = Presentation()
    for n in (1, 2):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        image = BytesIO()
        Image.new("RGB", (120, 90), "green").save(image, format="PNG")
        image.seek(0)
        slide.shapes.add_picture(image, Inches(5), Inches(3))
        if case == "visual_only":
            continue
        for left, content in [
            (1, f"Mass is a measure of inertia in sample {n}."),
            (5, "Figure 1: Force → motion" if case == "caption" else "Force is measured in newtons."),
        ]:
            slide.shapes.add_textbox(Inches(left), Inches(1), Inches(4), Inches(1)).text = content
    output = BytesIO()
    deck.save(output)
    data = output.getvalue()
    if fmt == "ppt":
        data = legacy(tmp_path, data)
    if case == "corrupt":
        data = data[:32]
    user = authorize(client, credentials())
    path = upload(client, user, data, "study." + fmt).json()["data"]["result_ref"]
    process(runner)
    detail = client.get(path).json()["data"]
    topics = client.get(path + "/topics").json()["data"]["items"]
    if case == "corrupt":
        assert detail["status"] == "failed" and not topics
        return
    assert detail["status"] == "needs_attention", detail
    if case == "visual_only":
        assert not topics and detail["review_reason"] == "no_text"
        return
    assert topics
    clo = client.get(path + "/topics/" + topics[0]["topic_id"] + "/clo").json()["data"]
    assert all("Figure" not in i["answer_key"] for i in clo["assessment_blueprint"])
    for n in (1, 2):
        page = client.get(path + f"/pages/{n}").json()["data"]
        assert page["preview"] == "available"
        assert page["blocks"][0]["text"] == f"Mass is a measure of inertia in sample {n}."
        assert page["blocks"][1]["text"] == (
            "Figure 1: Force → motion" if case == "caption" else "Force is measured in newtons."
        )
        assert any(e["position"] == n and e["text"] == page["blocks"][0]["text"] for e in clo["evidence"])


def test_column_order_and_notation(client, runner):
    user = authorize(client, credentials())
    path = upload(client, user, pdf(columns=True)).json()["data"]["result_ref"]
    process(runner)
    page = client.get(path + "/pages/1").json()["data"]
    assert [b["text"] for b in page["blocks"]] == [
        "Left one",
        "Left two",
        "Left three",
        "Right one",
        "Right two",
        "v = d / t",
    ]
    assert page["blocks"][-1]["uncertain"]
    assert not client.get(path + "/topics").json()["data"]["items"]


def test_partial_and_deleted_revisions(client, runner):
    from pydantic import ValidationError

    from app.materials.compiler import CLO

    user = authorize(client, credentials())
    path = upload(
        client,
        user,
        b"# Units\n\nSpeed is distance per unit time.\n\n# Graph\n\nSee figure 1.\n\nx = y",
        "lesson.txt",
    ).json()["data"]["result_ref"]
    process(runner)
    topics = client.get(path + "/topics").json()["data"]["items"]
    assert len(topics) == 1 and topics[0]["title"] == "# Units"
    url = path + "/topics/" + topics[0]["topic_id"] + "/clo"
    clo = client.get(url).json()["data"]
    clo.pop("current")
    with pytest.raises(ValidationError):
        CLO.model_validate({**clo, "schema_version": 99})
    with pytest.raises(ValidationError):
        CLO.model_validate({**clo, "assessment_blueprint": []})
    assert client.post(path + "/recompile", headers=proof(user)).status_code == 202
    process(runner)
    assert client.delete(path, headers=proof(user)).status_code == 204
    assert client.get(url + "?revision=" + clo["extraction_revision_id"]).status_code == 404
    assert client.get(url).status_code == 404
    process(runner)


@pytest.mark.parametrize("retain", [True, False])
def test_history_choice(client, runner, app, retain):
    from app.materials.models import Outcome

    user = authorize(client, credentials())
    item = upload(client, user, b"Gravity is a force.", "gravity.txt").json()["data"]["material"]
    process(runner)
    ident = uuid4()
    with app.state.sessions.begin() as db:
        db.add(
            Outcome(
                id=ident,
                learner_id=UUID(user["learner_id"]),
                material_id=UUID(item["material_id"]),
                source_revision_id=UUID(item["source_revision_id"]),
                attempted_on=db_now(db).date(),
                kind="diagnostic",
                score=75,
                scorable=4,
                skipped=1,
                uncertain=0,
                invalidated=0,
            )
        )
    url = "/api/v1/retired-outcomes"
    assert client.get(url).json()["data"]["items"] == []
    path = ROOT + "/" + item["material_id"]
    assert (
        client.delete(path + ("?retain_summary=true" if retain else ""), headers=proof(user)).status_code
        == 204
    )
    process(runner)
    result = client.get(url).json()["data"]["items"]
    if retain:
        assert len(result) == 1 and result[0]["score"] == 75
        assert set(result[0]) == {
            "attempted_on",
            "kind",
            "id",
            "score",
            "scorable",
            "skipped",
            "uncertain",
            "invalidated",
        }
        assert client.delete(url + "/" + str(ident), headers=proof(user)).status_code == 204
    else:
        assert not result
    with app.state.sessions.begin() as db:
        assert not db.get(Outcome, ident)


def test_terminology_and_relationships(client, runner):
    user = authorize(client, credentials())
    data = "THERMODYNAMICS\n\nBuilds on energy\n\nRelated to entropy\n\nHeat is energy transferred by a temperature difference.\n\nFor example, a hot object warms a cool one."
    path = upload(client, user, data.encode(), "intro.txt").json()["data"]["result_ref"]
    process(runner)
    listing = client.get(path + "/topics").json()["data"]
    topic = listing["items"][0]
    assert topic["title"] == "THERMODYNAMICS"
    clo = client.get(path + "/topics/" + topic["topic_id"] + "/clo").json()["data"]
    assert [p["origin"] for p in clo["prerequisites"]] == ["inferred", "weak"]
    assert clo["examples"] and clo["definitions"] and clo["glossary"]
    assert client.get(ROOT + "?q=intr").json()["data"]["items"]
    assert not client.get(ROOT + "?q=%25").json()["data"]["items"]


def test_scanned_only_and_archive_safety(client, runner):
    from zipfile import ZIP_DEFLATED, ZipFile

    user = authorize(client, credentials())
    scan = BytesIO()
    Image.new("RGB", (180, 240), "green").save(scan, format="PDF")
    path = upload(client, user, scan.getvalue(), "scan.pdf").json()["data"]["result_ref"]
    process(runner)
    info = client.get(path).json()["data"]
    assert info["status"] == "needs_attention" and "OCR" in info["message"]
    assert not client.get(path + "/topics").json()["data"]["items"]
    assert client.get(path + "/pages/1").json()["data"]["quality"] == "image_only"
    assert client.get(path + "/pages/1/preview").status_code == 200
    for name, size in [("../outside", 8), ("ppt/vbaProject.bin", 8), ("ppt/oversized.xml", 2 * 1024**2)]:
        stream = BytesIO(slides())
        with ZipFile(stream, "a", compression=ZIP_DEFLATED) as package:
            package.writestr(name, b"0" * size)
        url = upload(client, user, stream.getvalue(), "bad.pptx").json()["data"]["result_ref"]
        process(runner)
        assert client.get(url).json()["data"]["status"] == "failed"
        assert not client.get(url + "/topics").json()["data"]["items"]


def test_merged_cells_and_notes(client, runner):
    from pptx import Presentation

    deck = Presentation(BytesIO(slides(visual=True)))
    slide = deck.slides[0]
    table = next(s.table for s in slide.shapes if s.has_table)
    table.cell(0, 0).merge(table.cell(0, 1))
    from pptx.enum.shapes import MSO_CONNECTOR
    from pptx.util import Inches

    left = slide.shapes.add_textbox(Inches(2), Inches(2), Inches(1), Inches(1))
    right = slide.shapes.add_textbox(Inches(5), Inches(2), Inches(1), Inches(1))
    left.text = "Seed"
    right.text = "Plant"
    connector = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, 0, 0, 1, 1)
    connector.begin_connect(left, 3)
    connector.end_connect(right, 1)
    slide.notes_slide.notes_text_frame.text = "A private teaching note."
    picture = next(s for s in slide.shapes if s._element.xpath(".//a:blip"))
    picture._element.xpath(".//p:cNvPr")[0].set("descr", "A green leaf on red.")
    stream = BytesIO()
    deck.save(stream)
    user = authorize(client, credentials())
    path = upload(client, user, stream.getvalue(), "notes.pptx").json()["data"]["result_ref"]
    process(runner)
    page = client.get(path + "/pages/1").json()["data"]
    assert page["quality"] == "uncertain"
    assert any(b["kind"] == "table" and b["uncertain"] and b["warning"] for b in page["blocks"])
    assert any(b["kind"] == "notes" and b["text"] == "A private teaching note." for b in page["blocks"])
    assert page["media"][0]["alt"] == "A green leaf on red."
    assert any(m["description"] == "A connector joins “Seed” and “Plant”." for m in page["media"])
    topics = client.get(path + "/topics").json()["data"]["items"]
    assert (
        topics
        and "private teaching note" not in client.get(path + "/topics/" + topics[0]["topic_id"] + "/clo").text
    )


def test_compiler_follows_identity_lock_order(client, app, runner):
    from concurrent.futures import ThreadPoolExecutor
    from queue import Queue
    from time import monotonic, sleep

    owner = authorize(client, credentials())["learner_id"]
    pids = Queue()

    def eligible():
        with runner[0].begin() as db:
            pids.put(db.scalar(text("SELECT pg_backend_pid()")))
            return db.scalar(text("SELECT doc.allowed(:id)"), {"id": owner})

    with ThreadPoolExecutor(max_workers=1) as pool:
        with app.state.sessions.begin() as api:
            api.execute(
                text("SELECT id FROM identity.access_fences WHERE scope_learner_id=:id FOR UPDATE"),
                {"id": owner},
            )
            result = pool.submit(eligible)
            pid = pids.get(timeout=10)
            deadline = monotonic() + 10
            while not api.scalar(text("SELECT pg_backend_pid()=ANY(pg_blocking_pids(:pid))"), {"pid": pid}):
                assert monotonic() < deadline
                sleep(0.02)
            # A worker waiting on the fence must not already hold the learner row.
            api.execute(
                text("SELECT id FROM identity.learners WHERE id=:id FOR UPDATE NOWAIT"), {"id": owner}
            )
        assert result.result(timeout=10)
