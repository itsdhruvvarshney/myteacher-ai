"""Isolated rendering. Store one immutable private range-readable object per attempt."""

import hashlib
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

from app.materials import storage


def invoke(folder, mode, output, timeout):
    with subprocess.Popen(
        [sys.executable, "-I", "-B", str(Path(__file__).with_name("visual_child.py")), mode],
        cwd=folder,
        env={
            "LANG": "C.UTF-8",
            "HOME": str(folder),
            "TMPDIR": str(folder),
            "PATH": "/usr/bin:/bin",
            "SAL_USE_VCLPLUGIN": "svp",
            "OMP_NUM_THREADS": "1",
        },
        stdin=subprocess.DEVNULL,
        stdout=output,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    ) as process:
        try:
            return process.wait(timeout=timeout)
        finally:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass


def convert(folder):
    # One worker per container, with a private tmpfs. A fresh office profile
    # can request one bootstrap restart (exit 81) before opening the file.
    deadline = time.monotonic() + 32
    for attempt in range(2):
        existing = set(Path("/tmp").glob("OSL_PIPE_SingleOfficeIPC_*"))
        try:
            code = invoke(
                folder,
                "office" if not attempt else "restart",
                subprocess.DEVNULL,
                max(0, deadline - time.monotonic()),
            )
        finally:
            for pipe in set(Path("/tmp").glob("OSL_PIPE_SingleOfficeIPC_*")) - existing:
                if not pipe.is_symlink() and pipe.is_socket() and pipe.stat().st_uid == os.getuid():
                    pipe.unlink(missing_ok=True)
        if code != 81:
            return code
    return 81


def build(config, task, path, result):
    count = len(result["pages"])
    folder = path.parent / "visual"
    folder.mkdir()
    pdf = folder / "source.pdf"
    try:
        if task.format in ("PPTX", "PPT"):
            path.rename(folder / ("source.ppt" if task.format == "PPT" else "source.pptx"))
            code = convert(folder)
            if code or not pdf.is_file() or pdf.is_symlink():
                return {"error": "conversion"}
        else:
            path.rename(pdf)
        with (path.parent / "frames").open("w+b") as stream:
            code = invoke(folder, str(count), stream, 32)
            if code:
                return {"error": "count" if code == 8 else "render"}
            stream.seek(0)
            frames = []
            for _ in range(count):
                header = stream.read(4)
                length = int.from_bytes(header, "big")
                if len(header) != 4 or length > 4 * 1024**2:
                    return {"error": "render"}
                start = stream.tell()
                image = stream.read(length)
                if not length or len(image) != length or not image.startswith(b"\xff\xd8"):
                    frames.append(None)
                else:
                    frames.append([start, length, hashlib.sha256(image).hexdigest()])
            if not any(frames):
                return {"error": "render"}
            preview_id = uuid4()
            size = stream.tell()
            stream.seek(0)
            storage.put(config, task.owner, preview_id, stream, size)
            return {"id": str(preview_id), "frames": frames}
    except subprocess.TimeoutExpired:
        return {"error": "timeout"}
    except storage.STORAGE_ERRORS:
        return {"error": "storage"}
