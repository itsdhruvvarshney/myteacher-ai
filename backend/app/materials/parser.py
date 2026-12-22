"""Bounded document extraction. Invoked in a child with no application credentials."""

import ctypes
import errno
import json
import re
import resource
import runpy
import sys
import unicodedata
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

import pdfplumber
from defusedxml.ElementTree import fromstring
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER
from pypdf import PdfReader

MAX_PAGES = 300
MAX_TEXT = 1500000
HEADING = re.compile(r"^(chapter|unit|section|part|lesson)\s+[\w.]+|^\d+(?:\.\d+)+\s+\S", re.I)
BULLET = re.compile(r"^(?:[•●▪◦→\-*]|\d+[.)])\s+")


class Invalid(Exception):
    pass


def restrict():
    # The isolated interpreter omits the application from sys.path. Load the
    # trusted sibling by absolute path before opening any untrusted input.
    sandbox = Path(__file__).resolve().with_name("visual_child.py")
    runpy.run_path(str(sandbox))["restrict"](False)
    for limit, n in (
        (resource.RLIMIT_CPU, 16),
        (resource.RLIMIT_AS, 640 * 1024**2),
        (resource.RLIMIT_FSIZE, 12 * 1024**2),
        (resource.RLIMIT_NOFILE, 64),
        (resource.RLIMIT_CORE, 0),
    ):
        resource.setrlimit(limit, (n, n))
    sec = ctypes.CDLL("libseccomp.so.2")
    sec.seccomp_init.restype = ctypes.c_void_p
    ctx = ctypes.c_void_p(sec.seccomp_init(0x7FFF0000))
    if not ctx:
        raise RuntimeError()
    for name in (
        "socket",
        "connect",
        "execve",
        "execveat",
        "fork",
        "vfork",
        "clone",
        "clone3",
        "ptrace",
        "process_vm_readv",
        "kill",
    ):
        num = sec.seccomp_syscall_resolve_name(name.encode())
        if num == -1 or sec.seccomp_rule_add(ctx, 0x50000 | errno.EPERM, num, 0):
            raise RuntimeError()
    if sec.seccomp_load(ctx):
        raise RuntimeError()
    sec.seccomp_release(ctx)


def clean(value):
    s = unicodedata.normalize("NFC", str(value or ""))
    return "".join(ch for ch in s if ch in "\n\t" or unicodedata.category(ch) not in ("Cc", "Cs")).strip()


def block(kind, value, level=None, rows=None):
    text = clean(value)
    if len(text) > 100000:
        raise Invalid("limit")
    if kind == "paragraph" and re.match(r"^(fig(?:ure)?\.?|diagram|chart)\s*\d", text, re.I):
        kind = "caption"
    if kind == "paragraph" and BULLET.match(text):
        kind = "list"
    if kind == "paragraph" and len(text) < 160 and HEADING.match(text):
        kind = "heading"
    result = {"kind": kind, "text": text}
    if kind == "heading":
        match = re.match(r"^(\d+(?:\.\d+)+)\s", text)
        result["level"] = len(match[1].split(".")) if match else level or 1
        result["candidate"] = "chapter" if re.match(r"^(chapter|unit|part)\b", text, re.I) else "section"
        result["verified"] = False
    if level and kind == "list":
        result["level"] = level
    if rows is not None:
        result["rows"] = rows
    if re.search(r"[=∫√∑±≈]|[\ue000-\uf8ff]", text) or "\ufffd" in text or "(cid:" in text:
        result["uncertain"] = True
    return result


def table(rows):
    cells = [[clean(c) for c in row] for row in rows]
    if not any(any(row) for row in cells):
        return block("table", "", rows=cells)
    item = block("table", "\n".join(" | ".join(row) for row in cells), rows=cells)
    if len(rows) < 2 or any(len(row) != len(rows[0]) or None in row for row in rows):
        item["uncertain"] = True
    return item


def pdf_page(page):
    found = []
    boxes = []
    if len(page.chars) > 100000 or len(page.lines) + len(page.rects) > 5000:
        raise Invalid("limit")
    for grid in page.find_tables():
        found.append((grid.bbox[1], grid.bbox[0], table(grid.extract())))
        boxes.append(grid.bbox)

    def outside(obj):
        return not any(x <= obj["x0"] <= r and y <= obj["top"] <= b for x, y, r, b in boxes)

    body = page.filter(outside)
    # A continuous central gutter with multiple baselines on each side is
    # evidence for two columns. Otherwise retain the ordinary line order.
    center = page.width / 2
    chars = body.chars
    columns = (
        not boxes
        and not any(c["x0"] < center + 10 and c["x1"] > center - 10 for c in chars)
        and all(
            len({round(c["top"] / 5) for c in chars if (c["x0"] < center) == left}) >= 3
            for left in (True, False)
        )
    )
    if columns:
        lines = body.filter(lambda c: c["x0"] < center).extract_text_lines(return_chars=True)
        lines += body.filter(lambda c: c["x0"] >= center).extract_text_lines(return_chars=True)
    else:
        lines = body.extract_text_lines(return_chars=True)
    previous = None
    for line in lines:
        line["height"] = line["bottom"] - line["top"]
        size = max((c["size"] for c in line["chars"]), default=0)
        text = line["text"]
        heading = (
            size >= 16
            and len(text) < 150
            and not text.endswith((".", "!", "?"))
            and not text.isdecimal()
            and not BULLET.match(text)
        )
        item = block("heading" if heading else "paragraph", text, 1 if size >= 20 else 2)
        # Join adjacent lines only when the same column and typography continue.
        if (
            previous
            and item["kind"] == "paragraph"
            and found[-1][2]["kind"] == "paragraph"
            and abs(previous["x0"] - line["x0"]) < 3
            and abs(previous["height"] - line["height"]) < 1
            and 0 <= line["top"] - previous["bottom"] < 0.55 * line["height"]
            and len(found[-1][2]["text"]) + len(text) < 8000
        ):
            found[-1][2]["text"] += "\n" + item["text"]
            if item.get("uncertain"):
                found[-1][2]["uncertain"] = True
            previous = line
            continue
        found.append(
            (line["top"] + (page.height if columns and line["x0"] >= center else 0), line["x0"], item)
        )
        previous = line
    media = [
        {
            "kind": "image",
            "order": i + 1,
            "bounds_points": [round(float(image[key]), 2) for key in ("x0", "top", "x1", "bottom")],
            "pixels": list(image.get("srcsize") or ()),
        }
        for i, image in enumerate(page.images)
    ]
    if page.curves or any(outside(obj) for obj in page.rects):
        media.append({"kind": "drawing", "order": len(media) + 1})
    return [v[2] for v in sorted(found, key=lambda v: v[:2])], media


def pdf(path):
    reader = PdfReader(path, strict=False)
    if reader.is_encrypted:
        raise Invalid("protected")
    if not 1 <= len(reader.pages) <= MAX_PAGES:
        raise Invalid("limit")
    root = reader.root_object
    names = root["/Names"] if "/Names" in root else {}
    if (
        "/AA" in root
        or "/JavaScript" in names
        or "/EmbeddedFiles" in names
        or ("/OpenAction" in root and isinstance(root["/OpenAction"], dict))
    ):
        raise Invalid("active")
    info = reader.metadata
    meta = {
        "title": clean(info.title if info else "")[:200],
        "author": clean(info.author if info else "")[:200],
        "language": clean(root.get("/Lang"))[:32],
    }
    with pdfplumber.open(path) as doc:
        if len(doc.pages) != len(reader.pages):
            raise Invalid("corrupt")
        return normalize(meta, doc.pages, pdf_page, "page")


def ppt_page(slide):
    blocks = []
    media = []

    # Describe only explicitly connected, labelled shapes. Proximity is
    # insufficient evidence for a relationship or an arrow direction.
    labels = {s.shape_id: clean(s.text) for s in slide.shapes if s.has_text_frame and 0 < len(s.text) <= 120}

    def describe(shape):
        if shape.shape_type != MSO_SHAPE_TYPE.LINE:
            return None
        start = shape._element.xpath(".//a:stCxn/@id")
        end = shape._element.xpath(".//a:endCxn/@id")
        if len(start) != 1 or len(end) != 1:
            return None
        left, right = labels.get(int(start[0])), labels.get(int(end[0]))
        if not left or not right or left == right:
            return None
        return f"A connector joins “{left}” and “{right}”."

    def inspect(shapes):
        for shape in shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                inspect(shape.shapes)
                continue
            if shape.has_table:
                continue
            if shape.has_chart:
                kind = "chart"
            elif shape._element.xpath(".//a:blip[@r:embed]"):
                kind = "image"
            elif shape.shape_type in (
                MSO_SHAPE_TYPE.AUTO_SHAPE,
                MSO_SHAPE_TYPE.LINE,
                MSO_SHAPE_TYPE.FREEFORM,
            ):
                kind = "drawing"
            elif not shape.has_text_frame:
                kind = "unsupported"
            else:
                continue
            alt = shape._element.xpath(".//p:cNvPr/@descr")
            media.append(
                {
                    "alt": clean(alt[0])[:500] if alt else "",
                    "description": describe(shape),
                    "bounds_emu": [shape.left, shape.top, shape.width, shape.height],
                    "kind": kind,
                    "order": len(media) + 1,
                    "shape_id": shape.shape_id,
                }
            )

    inspect(slide.shapes)
    title = slide.shapes.title

    def ordered(shapes):
        for s in sorted(shapes, key=lambda s: (s.top or 0, s.left or 0)):
            if s.shape_type == MSO_SHAPE_TYPE.GROUP:
                yield from ordered(s.shapes)
            else:
                yield s

    for shape in ordered(slide.shapes):
        if shape.has_table:
            blocks.append(
                table([[None if c.is_spanned else c.text for c in row.cells] for row in shape.table.rows])
            )
        elif shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                if not p.text.strip():
                    continue
                bullet = bool(
                    p.level
                    or p._p.xpath("./a:pPr/a:buChar|./a:pPr/a:buAutoNum")
                    or (
                        shape.is_placeholder
                        and shape.placeholder_format.type in (PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT)
                        and not p._p.xpath("./a:pPr/a:buNone")
                    )
                )
                is_title = title is not None and shape.shape_id == title.shape_id
                kind = "heading" if is_title else "list" if bullet else "paragraph"
                blocks.append(block(kind, p.text, p.level + 1))
    if slide.has_notes_slide:
        notes = slide.notes_slide.notes_text_frame
        if notes and notes.text.strip():
            blocks.append(block("notes", notes.text))
    return blocks, media


def check_chart_data(data):
    # Charts can carry their cached data in an embedded, non-macro OOXML workbook.
    # Keep the exception narrow. Reject nested packages, links and active content.
    with ZipFile(BytesIO(data)) as book:
        entries = book.infolist()
        if len(entries) > 300 or sum(f.file_size for f in entries) > 8 * 1024**2:
            raise Invalid("limit")
        if "xl/workbook.xml" not in book.namelist():
            raise Invalid("active")
        for f in entries:
            name = f.filename.lower()
            if (
                name.startswith("/")
                or ".." in name
                or "\\" in name
                or not name.endswith((".xml", ".rels"))
                or f.flag_bits & 1
            ):
                raise Invalid("active")
            root = fromstring(book.read(f), forbid_dtd=True)
            if any(
                e.get("TargetMode") == "External" or "macroenabled" in e.get("ContentType", "").lower()
                for e in root.iter()
            ):
                raise Invalid("active")


def pptx(path):
    with ZipFile(path) as z:
        entries = z.infolist()
        if len(entries) > 2500 or sum(f.file_size for f in entries) > 80 * 1024**2:
            raise Invalid("limit")
        names = set()
        workbook_bytes = 0
        for f in entries:
            name = f.filename
            if f.flag_bits & 1:
                raise Invalid("protected")
            if name in names or name.startswith("/") or ".." in name.split("/") or "\\" in name:
                raise Invalid("corrupt")
            names.add(name)
            if f.file_size > 24 * 1024**2 or f.file_size > max(1024**2, f.compress_size * 200):
                raise Invalid("limit")
            if any(s in name.lower() for s in ("vbaproject", "activex")) or (
                "/embeddings/" in name.lower() and not name.lower().endswith(".xlsx")
            ):
                raise Invalid("active")
            if name.lower().endswith(".xlsx"):
                workbook_bytes += f.file_size
                if workbook_bytes > 8 * 1024**2 or not name.startswith("ppt/embeddings/"):
                    raise Invalid("limit")
                check_chart_data(z.read(f))
            if name.lower().endswith((".xml", ".rels")):
                tree = fromstring(z.read(f), forbid_dtd=True)
                if any(
                    e.tag.endswith("}oleObj") or "macroenabled" in e.get("ContentType", "").lower()
                    for e in tree.iter()
                ):
                    raise Invalid("active")
                if name.endswith(".rels") and any(
                    e.get("TargetMode") == "External" and not e.get("Type", "").endswith("/hyperlink")
                    for e in tree
                ):
                    raise Invalid("active")
        if "ppt/presentation.xml" not in names or "[Content_Types].xml" not in names:
            raise Invalid("corrupt")
    doc = Presentation(path)
    info = doc.core_properties
    return normalize(
        {
            "title": clean(info.title)[:200],
            "author": clean(info.author)[:200],
            "language": clean(info.language)[:32],
        },
        doc.slides,
        ppt_page,
        "slide",
    )


def normalize(meta, pages, extract, kind):
    if not 1 <= len(pages) <= (3000 if kind == "paragraph" else MAX_PAGES):
        raise Invalid("limit")
    result = []
    sections = []
    chars = 0
    count = 0
    ancestry = []
    for pos, page in enumerate(pages, 1):
        try:
            blocks, media = extract(page)
            if len(media) > 500 or sum(len(p["media"]) for p in result) + len(media) > 12000:
                raise Invalid("limit")
            for ref in media:
                ref.update(position=pos, locator_kind=kind, reference_id=str(uuid4()))
            blocks = [b for b in blocks if b["text"]]
            quality = "visuals_excluded" if media else "text"
            if not any(any(c.isalnum() for c in b["text"]) for b in blocks):
                quality = "image_only" if media else "no_text"
            elif any(b.get("uncertain") for b in blocks):
                quality = "uncertain"
        except (MemoryError, Invalid):
            raise
        except Exception:
            blocks, media, quality = [], [], "unreadable"
        for order, b in enumerate(blocks, 1):
            chars += len(b["text"])
            count += 1
            if chars > MAX_TEXT or count > 15000 or len(sections) > 1500:
                raise Invalid("limit")
            if b.get("uncertain"):
                b["warning"] = (
                    "Check cell associations against the original table."
                    if b["kind"] == "table"
                    else "Check symbols and notation against the original."
                )
            b.update(position=pos, order=order, locator_kind=kind, reference_id=str(uuid4()))
            for label, candidate in (
                ("learning objective", "objective"),
                ("prerequisite", "prerequisite"),
                ("concept", "concept"),
            ):
                if re.match(r"^" + label + r"s?\s*:", b["text"], re.I):
                    b["suggestion"] = {"kind": candidate, "verified": False}
            if b["kind"] == "heading":
                while ancestry and ancestry[-1]["level"] >= b["level"]:
                    ancestry.pop()
                item = {
                    k: b[k] for k in ("reference_id", "position", "level", "candidate", "verified", "text")
                }
                item["text"] = item["text"][:240]
                item["parent"] = ancestry[-1]["reference_id"] if ancestry else None
                sections.append(item)
                ancestry.append(item)
            b["section"] = ancestry[-1]["reference_id"] if ancestry else None
        result.append(dict(position=pos, quality=quality, blocks=blocks, media=media))
        if hasattr(page, "close"):
            page.close()
    if kind == "page" and len(result) >= 3:
        from collections import Counter

        footers = Counter(p["blocks"][-1]["text"] for p in result if p["blocks"])
        repeated = Counter(p["blocks"][0]["text"] for p in result if p["blocks"])
        ignored = set()
        last = None
        for p in result:
            for b in p["blocks"]:
                first = b["order"] == 1 and repeated[b["text"]] >= max(3, len(result) * 0.6)
                last_line = b["order"] == len(p["blocks"]) and footers[b["text"]] >= max(3, len(result) * 0.6)
                if (first or last_line) and len(p["blocks"]) > 1 and len(b["text"]) < 160:
                    b["kind"] = "running_header" if first else "running_footer"
                    ignored.add(b["reference_id"])
                if b["section"] in ignored:
                    b["section"] = last
                else:
                    last = b["section"]
        sections = [s for s in sections if s["reference_id"] not in ignored]
        for s in sections:
            if s["parent"] in ignored:
                s["parent"] = None
    if not meta["language"]:
        sample = " ".join(b["text"][:200] for page in result[:10] for b in page["blocks"][:12])
        if re.search("[\u0900-\u097f]", sample):
            meta["language"] = "und-Deva"
            meta["language_basis"] = "script_only"
    return dict(metadata=meta, sections=sections, pages=result)


def plain(path):
    if path.stat().st_size > MAX_TEXT * 4:
        raise Invalid("limit")
    try:
        source = path.read_text(encoding="utf-8-sig")
    except UnicodeError:
        raise Invalid("encoding")
    if not source.strip() or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", source):
        raise Invalid("encoding")
    paragraphs = []
    current = []
    for line in source.splitlines() + [""]:
        heading = re.match(r"^(#{1,6})\s+\S", line)
        standalone = (
            not current
            and len(line.strip()) < 85
            and len(line.split()) <= 9
            and (line.isupper() or line.istitle())
            and not re.search(r"[.!?;:=]|^[-*#]", line)
        )
        special = standalone or heading or HEADING.match(line) or BULLET.match(line)
        if not line.strip() or special:
            if current:
                paragraphs.append(block("paragraph", "\n".join(current)))
                current = []
            if special:
                paragraphs.append(
                    block(
                        "heading" if heading or standalone else "paragraph",
                        line,
                        len(heading[1]) if heading else None,
                    )
                )
        else:
            current.append(line)
        if len(paragraphs) > 3000:
            raise Invalid("limit")
    title = paragraphs[0]["text"][:200] if paragraphs[0]["kind"] == "heading" else ""
    return normalize(
        {"title": title, "author": "", "language": ""}, paragraphs, lambda b: ([b], []), "paragraph"
    )


if __name__ == "__main__":
    restrict()
    path = Path(sys.argv[1])
    try:
        result = {"PDF": pdf, "TXT": plain, "PPT": pptx, "PPTX": pptx}[sys.argv[2]](path)
    except Invalid as exc:
        result = {"failure": str(exc)}
    except MemoryError:
        result = {"failure": "limit"}
    except Exception:
        result = {"failure": "corrupt"}
    print(json.dumps(result, ensure_ascii=False))
