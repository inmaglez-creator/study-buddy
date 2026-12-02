"""Junta las fotos de la carpeta de un examen en un solo PDF (una foto por página A4).

Uso:
    python fotos_a_pdf.py <carpeta_del_examen> "<Subject> Y7 - <examen> - <AAAA-MM-DD>.pdf"

Coge las JPG/JPEG/PNG/WEBP de la carpeta ordenadas por nombre (01_…, 02_…) y después
las de sus subcarpetas (p. ej. `workbook/`, `libro-pp28-63/`), respeta la orientación EXIF y guarda el PDF dentro de la misma carpeta. Si ya hay un PDF con ese
nombre, lo sustituye.
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps, JpegImagePlugin  # noqa: F401 (el PDF guarda las páginas en JPEG)

A4 = (1654, 2339)  # A4 a 200 ppp
MARGEN = 40


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    carpeta = Path(sys.argv[1])
    salida = carpeta / sys.argv[2]
    fotos = sorted(
        (f for f in carpeta.rglob("*") if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")),
        key=lambda f: (len(f.relative_to(carpeta).parts), f.relative_to(carpeta).as_posix()),
    )
    if not fotos:
        sys.exit(f"No hay fotos en {carpeta}")

    paginas = []
    for f in fotos:
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        pagina = Image.new("RGB", A4 if im.height >= im.width else A4[::-1], "white")
        im.thumbnail((pagina.width - 2 * MARGEN, pagina.height - 2 * MARGEN))
        pagina.paste(im, ((pagina.width - im.width) // 2, (pagina.height - im.height) // 2))
        paginas.append(pagina)

    paginas[0].save(salida, save_all=True, append_images=paginas[1:], resolution=200, quality=85)
    print(f"{salida.name}: {len(paginas)} páginas, {salida.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
