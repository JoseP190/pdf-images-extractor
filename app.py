"""
UI sencilla: subir PDF y descargar imágenes en un ZIP.
Ejecutar: python app.py
"""
import io
import zipfile
from pathlib import Path

import fitz
from flask import Flask, render_template, request, send_file

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB


def extraer_imagenes_a_lista(ruta_pdf: Path):
    """Extrae todas las imágenes del PDF. Genera (nombre_archivo, bytes)."""
    doc = fitz.open(ruta_pdf)
    nombre_base = ruta_pdf.stem

    for num_pagina in range(len(doc)):
        pagina = doc[num_pagina]
        for img_index, img_info in enumerate(pagina.get_images(full=True)):
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
                ext = base_image["ext"]
                nombre = f"{nombre_base}_p{num_pagina + 1}_{img_index + 1}.{ext}"
                yield nombre, base_image["image"]
            except Exception:
                pass
    doc.close()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method != "POST":
        return render_template("index.html", mensaje=None, total=None)

    archivo = request.files.get("pdf")
    if not archivo or archivo.filename == "":
        return render_template("index.html", mensaje="Elige un archivo PDF.", total=None)

    if not archivo.filename.lower().endswith(".pdf"):
        return render_template("index.html", mensaje="El archivo debe ser un PDF.", total=None)

    # Guardar temporalmente para PyMuPDF
    ruta_tmp = Path(archivo.filename)
    try:
        archivo.save(ruta_tmp)
        imagenes = list(extraer_imagenes_a_lista(ruta_tmp))
    finally:
        if ruta_tmp.exists():
            ruta_tmp.unlink()

    if not imagenes:
        return render_template("index.html", mensaje="No se encontraron imágenes en el PDF.", total=0)

    # ZIP en memoria
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for nombre, datos in imagenes:
            zf.writestr(nombre, datos)
    buffer.seek(0)

    nombre_zip = Path(archivo.filename).stem + "_imagenes.zip"
    return send_file(
        buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=nombre_zip,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
