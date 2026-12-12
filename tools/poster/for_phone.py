"""Make phone-friendly copies of the poster:  py tools/poster/for_phone.py patna-a0-v6

<name>-phone.pdf   page 1 is the whole map, pages 2-10 are nine close-up parts
<name>-highres.png the whole A0 map as one image at about 300 dots per inch
"""
import copy, pathlib, sys
import pypdfium2
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

OUT = pathlib.Path(__file__).parent / "out"
name = sys.argv[1]
source = OUT / f"{name}.pdf"

reader = PdfReader(source)
writer = PdfWriter()
page = writer.add_page(reader.pages[0])
W, H = float(page.mediabox.width), float(page.mediabox.height)
OVERLAP = 25 * 72 / 25.4  # 25 mm, so that no name is lost at a cut
tw, th = (W + 2 * OVERLAP) / 3, (H + 2 * OVERLAP) / 3
for row in range(3):  # top to bottom
    for col in range(3):
        x = col * (tw - OVERLAP)
        top = H - row * (th - OVERLAP)
        part = writer.add_page(reader.pages[0])
        box = RectangleObject([x, top - th, x + tw, top])
        part.mediabox = box
        part.cropbox = copy.copy(box)
phone = OUT / f"{name}-phone.pdf"
writer.write(phone)

doc = pypdfium2.PdfDocument(str(source))
image = doc[0].render(scale=14043 / doc[0].get_size()[0]).to_pil().convert("RGB")
# 256 colours is plenty for a map and keeps the file small enough to share
image.quantize(256, dither=0).save(OUT / f"{name}-highres.png", optimize=True)

check = pypdfium2.PdfDocument(str(phone))
check[5].render(scale=2.0).to_pil().save(OUT / "phone-check.png")
for f in (phone, OUT / f"{name}-highres.png"):
    print(f.name, round(f.stat().st_size / 1e6, 1), "MB")
print("pages:", len(check), "image:", image.size)
