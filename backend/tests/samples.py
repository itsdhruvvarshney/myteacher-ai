"""Tiny, generated sources shared by integration and browser checks."""

import base64
import json
from io import BytesIO

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def pdf(blank=False, locked=False, empty=False, visual=False, columns=False):
    doc = PdfWriter()
    doc.add_metadata({"/Title": "Mechanics"})
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    for n in (1, 2):
        page = doc.add_blank_page(width=500, height=600)
        if empty or (blank and n == 2):
            continue
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
        )
        content = DecodedStreamObject()
        content.set_data(
            f"BT /F1 22 Tf 50 510 Td (Chapter {n} Motion) Tj /F1 12 Tf 0 -40 Td (Physics example {n}) Tj 0 -30 Td (- Velocity) Tj 0 -25 Td (Speed is distance travelled per unit time.) Tj ET "
            "50 300 200 80 re S 150 300 m 150 380 l S 50 340 m 250 340 l S "
            "BT /F1 12 Tf 60 355 Td (Quantity) Tj 0 -40 Td (Speed) Tj ET ".encode()
            + (f"{'1 0 0' if n == 1 else '0 0 1'} rg 350 300 100 100 re f".encode() if visual else b"")
        )
        if columns:
            content.set_data(
                b"BT /F1 12 Tf 30 500 Td (Left one) Tj 0 -30 Td (Left two) Tj 0 -30 Td (Left three) Tj 260 60 Td (Right one) Tj 0 -30 Td (Right two) Tj 0 -30 Td (v = d / t) Tj ET"
            )
        page[NameObject("/Contents")] = doc._add_object(content)
    if locked:
        doc.encrypt("fixture-only")
    out = BytesIO()
    doc.write(out)
    return out.getvalue()


def slides(visual=False, image_only=False):
    deck = Presentation()
    deck.core_properties.title = "Plants"
    for n in (1, 2):
        slide = deck.slides.add_slide(deck.slide_layouts[1])
        slide.shapes.title.text = f"Botany {n}"
        frame = slide.placeholders[1].text_frame
        frame.text = f"Plant example {n}"
        paragraph = frame.add_paragraph()
        paragraph.level = 1
        paragraph.text = "Roots"
        frame.add_paragraph().text = "Roots absorb water from the soil."
        grid = slide.shapes.add_table(2, 2, Inches(1), Inches(5), Inches(4), Inches(1)).table
        grid.cell(0, 0).text = "Part"
        grid.cell(1, 0).text = "Leaf"
        if visual:
            image = Image.new("RGB", (240, 240), "red" if n == 1 else "blue")
            draw = ImageDraw.Draw(image)
            draw.ellipse((20, 30, 90, 180), fill="green")
            draw.line((55, 100, 55, 230), fill="white", width=6)
            stream = BytesIO()
            image.save(stream, format="PNG")
            stream.seek(0)
            slide.shapes.add_picture(stream, Inches(7), Inches(2), Inches(2), Inches(2))
            if image_only and n == 2:
                for shape in list(slide.shapes):
                    if not shape._element.xpath(".//a:blip"):
                        shape._element.getparent().remove(shape._element)
                continue
            slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(5), Inches(2.5), Inches(1.5), Inches(0.7))
            chart = CategoryChartData()
            chart.categories = ["Sun", "Shade"]
            chart.add_series("Growth", (n, 3))
            slide.shapes.add_chart(
                XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(5.5), Inches(4.3), Inches(4), Inches(2.8), chart
            )
    out = BytesIO()
    deck.save(out)
    return out.getvalue()


def browser_legacy():
    import os
    import subprocess
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as directory:
        src = Path(directory) / "fixture.pptx"
        src.write_bytes(slides(visual=True))
        subprocess.run(
            [
                "libreoffice",
                f"-env:UserInstallation={(src.parent / 'profile').as_uri()}",
                "--headless",
                "--convert-to",
                "ppt",
                "--outdir",
                directory,
                str(src),
            ],
            env={**os.environ, "HOME": directory, "XDG_CACHE_HOME": directory},
            check=True,
            timeout=30,
            stdout=subprocess.DEVNULL,
        )
        return src.with_suffix(".ppt").read_bytes()


if __name__ == "__main__":
    print(
        json.dumps(
            {
                name: base64.b64encode(data).decode()
                for name, data in [
                    ("pdf", pdf(visual=True)),
                    ("pptx", slides(visual=True)),
                    ("ppt", browser_legacy()),
                ]
            }
        )
    )
