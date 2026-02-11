# PDF Extractor

Extrae imágenes de archivos PDF. Puedes usarlo por **web** (subir PDF y descargar un ZIP) o por **consola** (carpetas de entrada/salida).

## Requisitos

- Python 3.x
- Dependencias: `pip install -r requirements.txt`

## Uso

### Opción 1: Interfaz web

```bash
python app.py
```

Abre http://localhost:5000, sube un PDF y descarga un ZIP con todas las imágenes.

### Opción 2: Línea de comandos

```bash
# Extraer de todos los PDF en la carpeta PDFinput → PDFoutput/imagenes
python extraer_imagenes.py

# Un solo PDF
python extraer_imagenes.py archivo.pdf

# Carpetas personalizadas
python extraer_imagenes.py -e C:\PDFs -s C:\imagenes
```

Por defecto usa la carpeta `PDFinput` como entrada y `PDFoutput/imagenes` como salida.

## Estructura del proyecto

- `app.py` — Servidor Flask para subir PDF y descargar ZIP
- `extraer_imagenes.py` — Script por consola
- `templates/index.html` — Página de la interfaz web
