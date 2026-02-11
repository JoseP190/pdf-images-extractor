"""
Extrae imágenes de PDF. Uso por consola:
  python extraer_imagenes.py                    → todos los PDF de PDFinput
  python extraer_imagenes.py archivo.pdf        → un PDF
  python extraer_imagenes.py -e C:\PDFs -s C:\img   → carpetas custom
"""
import argparse
import fitz  # PyMuPDF
from pathlib import Path


def extraer_imagenes_de_pdf(ruta_pdf: Path, carpeta_salida: Path) -> int:
    """
    Extrae todas las imágenes de un PDF y las guarda en carpeta_salida.
    Devuelve el número de imágenes extraídas.
    """
    doc = fitz.open(ruta_pdf)
    contador = 0

    for num_pagina in range(len(doc)):
        pagina = doc[num_pagina]
        lista_imagenes = pagina.get_images(full=True)

        for img_index, img_info in enumerate(lista_imagenes):
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
                extension = base_image["ext"]
                imagen_bytes = base_image["image"]

                # Nombre: nombre_pdf_pagina_indice.ext
                nombre_base = ruta_pdf.stem
                nombre_archivo = f"{nombre_base}_p{num_pagina + 1}_{img_index + 1}.{extension}"
                ruta_imagen = carpeta_salida / nombre_archivo

                with open(ruta_imagen, "wb") as f:
                    f.write(imagen_bytes)
                contador += 1
                print(f"  Guardada: {nombre_archivo}")
            except Exception as e:
                print(f"  Omitida imagen xref={xref}: {e}")

    doc.close()
    return contador


def main():
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Extrae imágenes de archivos PDF.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python extraer_imagenes.py
  python extraer_imagenes.py documento.pdf
  python extraer_imagenes.py doc1.pdf doc2.pdf -s C:\\imagenes
  python extraer_imagenes.py -e C:\\PDFs -s C:\\salida
        """,
    )
    parser.add_argument(
        "pdfs",
        nargs="*",
        type=Path,
        help="Archivo(s) PDF (opcional; si no se pasa, se usan todos los de la carpeta de entrada)",
    )
    parser.add_argument(
        "-e", "--entrada",
        type=Path,
        default=base / "PDFinput",
        help="Carpeta con PDFs (por defecto: PDFinput)",
    )
    parser.add_argument(
        "-s", "--salida",
        type=Path,
        default=base / "PDFoutput" / "imagenes",
        help="Carpeta donde guardar imágenes (por defecto: PDFoutput/imagenes)",
    )
    args = parser.parse_args()

    # Lista de PDFs: la que pasaron por consola o todos los de la carpeta
    if args.pdfs:
        pdfs = [p.resolve() for p in args.pdfs if p.suffix.lower() == ".pdf"]
        for p in args.pdfs:
            if p.suffix.lower() != ".pdf":
                print(f"Omitido (no es .pdf): {p}")
        if not pdfs:
            print("Ningún archivo PDF válido.")
            return
    else:
        carpeta_entrada = args.entrada.resolve()
        if not carpeta_entrada.exists():
            print(f"No existe la carpeta: {carpeta_entrada}")
            return
        pdfs = list(carpeta_entrada.glob("*.pdf"))
        if not pdfs:
            print(f"No hay archivos PDF en: {carpeta_entrada}")
            return

    carpeta_salida = args.salida.resolve()
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    print(f"Encontrados {len(pdfs)} PDF(s). Extrayendo imágenes...\n")
    total_imagenes = 0

    for ruta_pdf in pdfs:
        if not ruta_pdf.exists():
            print(f"No existe: {ruta_pdf}")
            continue
        print(f"Procesando: {ruta_pdf.name}")
        n = extraer_imagenes_de_pdf(ruta_pdf, carpeta_salida)
        total_imagenes += n
        print(f"  -> {n} imagen(es)\n")

    print(f"Listo. Total: {total_imagenes} imagen(es) en {carpeta_salida}")


if __name__ == "__main__":
    main()
