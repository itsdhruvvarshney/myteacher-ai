"""Disposable Linux process. Fail closed when kernel restrictions are unavailable."""

import ctypes as c
import errno
import os
import resource
import struct
import sys
from io import BytesIO
from pathlib import Path

OFFICE = "/usr/lib/libreoffice/program/soffice.bin"


def restrict(office):
    for limit, n in (
        (resource.RLIMIT_CPU, 25),
        (resource.RLIMIT_AS, (1400 if office else 700) * 1024**2),
        (resource.RLIMIT_FSIZE, 64 * 1024**2),
        (resource.RLIMIT_NOFILE, 128),
        (resource.RLIMIT_CORE, 0),
    ):
        resource.setrlimit(limit, (n, n))
    libc = c.CDLL(None, use_errno=True)
    if libc.prctl(38, 1, 0, 0, 0) or libc.syscall(444, 0, 0, 1) < 6:
        raise RuntimeError("Landlock v6 required")
    # Landlock's first 15 filesystem rights through REFER and TRUNCATE.
    rights = (1 << 15) - 1
    # Also isolate abstract Unix sockets and signals. LibreOffice uses a local profile pipe.
    attr = (c.c_uint64 * 3)(rights, 3, 3)
    rules = libc.syscall(444, c.byref(attr), 24, 0)
    if rules < 0:
        raise OSError(c.get_errno())

    def allow(path, access):
        if not os.path.exists(path):
            return
        fd = os.open(path, os.O_PATH)
        try:
            rule = c.create_string_buffer(struct.pack("=Qi", access, fd))
            if libc.syscall(445, rules, 1, rule, 0):
                raise OSError(c.get_errno())
        finally:
            os.close(fd)

    for path in ("/usr", "/etc/fonts", "/etc/libreoffice", "/var/cache/fontconfig", "/etc/alternatives"):
        allow(path, 12)
    for path in ("/etc/ld.so.cache", "/etc/localtime", "/dev/urandom", "/dev/random", "/etc/passwd"):
        allow(path, 4)
    allow("/dev/null", 6)
    allow(".", rights & ~1 if office else 12)
    if office:
        # LibreOffice binds one profile-specific Unix socket under /tmp.
        # Only MAKE_SOCK here. No reading, creating regular files or deleting.
        allow("/tmp", 1 << 9)
        allow(OFFICE, 5)
        allow("/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2", 5)
        allow("/usr/lib/aarch64-linux-gnu/ld-linux-aarch64.so.1", 5)
    if libc.syscall(446, rules, 0):
        raise OSError(c.get_errno())
    os.close(rules)
    sec = c.CDLL("libseccomp.so.2")
    sec.seccomp_init.restype = c.c_void_p
    ctx = c.c_void_p(sec.seccomp_init(0x7FFF0000))
    if not ctx:
        raise RuntimeError()
    # Allow only AF_UNIX. No IP sockets, raw sockets or netlink.
    comparison = c.create_string_buffer(struct.pack("=IIQQ", 0, 1, 1, 0))
    if sec.seccomp_rule_add_array(
        ctx, 0x50000 | errno.EPERM, sec.seccomp_syscall_resolve_name(b"socket"), 1, comparison
    ):
        raise RuntimeError()
    for name in (
        "ptrace",
        "process_vm_readv",
        "process_vm_writev",
        "io_uring_setup",
        "pidfd_getfd",
        "execveat",
        "mount",
        "unshare",
        "setns",
    ):
        num = sec.seccomp_syscall_resolve_name(name.encode())
        if num < 0 or sec.seccomp_rule_add(ctx, 0x50000 | errno.EPERM, num, 0):
            raise RuntimeError()
    if sec.seccomp_load(ctx):
        raise RuntimeError()
    sec.seccomp_release(ctx)


def convert():
    profile = Path.cwd() / "profile"
    user = profile / "user"
    legacy = Path("source.ppt").is_file()
    if sys.argv[1] == "office":
        user.mkdir(parents=True)
        (user / "registrymodifications.xcu").write_text(
            '<oor:items xmlns:oor="http://openoffice.org/2001/registry">'
            '<item oor:path="/org.openoffice.Office.Common/Security/Scripting">'
            '<prop oor:name="MacroSecurityLevel" oor:op="fuse"><value>3</value></prop>'
            '<prop oor:name="DisableMacrosExecution" oor:op="fuse"><value>true</value></prop>'
            "</item></oor:items>"
        )
    restrict(True)
    os.execv(
        OFFICE,
        [
            OFFICE,
            "-env:UserInstallation=" + profile.as_uri(),
            "--headless",
            "--nologo",
            "--norestore",
            "--nodefault",
            "--nofirststartwizard",
            *(["--infilter=MS PowerPoint 97"] if legacy else []),
            "--convert-to",
            "pptx:Impress MS PowerPoint 2007 XML"
            if legacy and Path.cwd().name == "legacy"
            else 'pdf:impress_pdf_Export:{"ExportHiddenSlides":{"type":"boolean","value":"true"}}',
            "--outdir",
            str(Path.cwd()),
            str(Path.cwd() / ("source.ppt" if legacy else "source.pptx")),
        ],
    )


def render(count):
    import pypdfium2 as pdfium
    from PIL import Image

    Image.init()
    restrict(False)
    with pdfium.PdfDocument("source.pdf") as doc:
        if len(doc) != count:
            sys.exit(8)
        used = 0
        for page in doc:
            data = b""
            try:
                width, height = page.get_size()
                if min(width, height) > 0 and max(width, height) / min(width, height) <= 30:
                    bitmap = page.render(scale=2000 / max(width, height))
                    with BytesIO() as out:
                        bitmap.to_pil().convert("RGB").save(out, "JPEG", quality=90, subsampling=0)
                        if out.tell() <= 4 * 1024**2 and used + out.tell() <= 60 * 1024**2:
                            data = out.getvalue()
                            used += len(data)
                    bitmap.close()
            except Exception:
                data = b""
            finally:
                page.close()
            sys.stdout.buffer.write(struct.pack(">I", len(data)))
            sys.stdout.buffer.write(data)


if __name__ == "__main__":
    if sys.argv[1] in ("office", "restart"):
        convert()
    else:
        render(int(sys.argv[1]))
