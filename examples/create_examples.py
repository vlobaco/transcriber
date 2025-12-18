#!/usr/bin/env python3
"""
Script para generar archivos de ejemplo para probar el servicio de extracción de texto.
Genera archivos PDF, Word y PowerPoint con contenido de ejemplo.
"""

import os
from pathlib import Path

# Importar librerías necesarias
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("Advertencia: reportlab no disponible. No se generará PDF de ejemplo.")

try:
    from docx import Document
    from docx.shared import Pt, Inches
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("Advertencia: python-docx no disponible. No se generará Word de ejemplo.")

try:
    from pptx import Presentation
    from pptx.util import Inches as PptxInches, Pt as PptxPt
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False
    print("Advertencia: python-pptx no disponible. No se generará PowerPoint de ejemplo.")


def create_example_pdf(output_path: str):
    """Crea un PDF de ejemplo con texto."""
    if not REPORTLAB_AVAILABLE:
        print("Saltando creación de PDF (reportlab no disponible)")
        return

    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter

    # Título
    c.setFont("Helvetica-Bold", 24)
    c.drawString(1 * inch, height - 1 * inch, "Documento PDF de Ejemplo")

    # Subtítulo
    c.setFont("Helvetica", 14)
    c.drawString(1 * inch, height - 1.5 * inch, "Este es un documento de prueba para el servicio de extracción de texto")

    # Contenido
    c.setFont("Helvetica", 12)
    y_position = height - 2.5 * inch

    paragraphs = [
        "Este documento contiene texto de ejemplo para probar la funcionalidad",
        "de extracción de texto desde archivos PDF.",
        "",
        "Características que se pueden probar:",
        "- Extracción de texto de múltiples párrafos",
        "- Manejo de diferentes tamaños de fuente",
        "- Preservación de saltos de línea",
        "",
        "El servicio debería ser capaz de extraer todo este texto",
        "y devolverlo en formato legible mediante el endpoint /extract.",
        "",
        "Fecha de generación: Ejemplo automatizado",
        "Tipo de archivo: PDF",
    ]

    for paragraph in paragraphs:
        c.drawString(1 * inch, y_position, paragraph)
        y_position -= 0.3 * inch

    c.save()
    print(f"✓ PDF de ejemplo creado: {output_path}")


def create_example_word(output_path: str):
    """Crea un documento Word de ejemplo."""
    if not DOCX_AVAILABLE:
        print("Saltando creación de Word (python-docx no disponible)")
        return

    doc = Document()

    # Título
    heading = doc.add_heading('Documento Word de Ejemplo', level=1)

    # Subtítulo
    doc.add_heading('Documento de prueba para extracción de texto', level=2)

    # Párrafos
    doc.add_paragraph(
        'Este es un documento de ejemplo creado para probar la funcionalidad '
        'de extracción de texto desde archivos Word (.docx).'
    )

    doc.add_paragraph(
        'El servicio debería ser capaz de extraer el texto de todos los párrafos, '
        'incluyendo títulos, subtítulos y contenido regular.'
    )

    # Lista con viñetas
    doc.add_heading('Características probadas:', level=3)
    doc.add_paragraph('Extracción de títulos y encabezados', style='List Bullet')
    doc.add_paragraph('Extracción de párrafos normales', style='List Bullet')
    doc.add_paragraph('Extracción de listas', style='List Bullet')
    doc.add_paragraph('Preservación del formato de texto', style='List Bullet')

    # Tabla
    doc.add_heading('Tabla de ejemplo:', level=3)
    table = doc.add_table(rows=3, cols=3)
    table.style = 'Light Grid Accent 1'

    # Encabezados de tabla
    headers = ['Campo 1', 'Campo 2', 'Campo 3']
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header

    # Datos de tabla
    data = [
        ['Dato A1', 'Dato A2', 'Dato A3'],
        ['Dato B1', 'Dato B2', 'Dato B3']
    ]
    for row_idx, row_data in enumerate(data, start=1):
        for col_idx, cell_data in enumerate(row_data):
            table.rows[row_idx].cells[col_idx].text = cell_data

    # Párrafo final
    doc.add_paragraph()
    doc.add_paragraph(
        'El servicio también debería extraer el texto de las tablas, '
        'como la mostrada arriba.'
    )

    doc.save(output_path)
    print(f"✓ Word de ejemplo creado: {output_path}")


def create_example_powerpoint(output_path: str):
    """Crea una presentación PowerPoint de ejemplo."""
    if not PPTX_AVAILABLE:
        print("Saltando creación de PowerPoint (python-pptx no disponible)")
        return

    prs = Presentation()
    prs.slide_width = PptxInches(10)
    prs.slide_height = PptxInches(7.5)

    # Slide 1: Título
    slide_layout = prs.slide_layouts[0]  # Title Slide
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]

    title.text = "Presentación de Ejemplo"
    subtitle.text = "Documento de prueba para extracción de texto"

    # Slide 2: Título y contenido
    slide_layout = prs.slide_layouts[1]  # Title and Content
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]

    title.text = "Características del Servicio"
    tf = content.text_frame
    tf.text = "El servicio puede extraer texto de:"

    p = tf.add_paragraph()
    p.text = "Archivos PDF"
    p.level = 1

    p = tf.add_paragraph()
    p.text = "Documentos Word (.doc, .docx)"
    p.level = 1

    p = tf.add_paragraph()
    p.text = "Presentaciones PowerPoint (.ppt, .pptx)"
    p.level = 1

    p = tf.add_paragraph()
    p.text = "Archivos de audio (usando Whisper)"
    p.level = 1

    # Slide 3: Más contenido
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]

    title.text = "Proceso de Extracción"
    tf = content.text_frame
    tf.text = "El proceso es simple:"

    steps = [
        "1. Sube tu archivo al endpoint /extract",
        "2. El servicio detecta el tipo de archivo",
        "3. Aplica el procesador correspondiente",
        "4. Devuelve el texto extraído en formato JSON"
    ]

    for step in steps:
        p = tf.add_paragraph()
        p.text = step
        p.level = 1

    # Slide 4: Conclusión
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]

    title.text = "Conclusión"
    tf = content.text_frame
    tf.text = (
        "Esta presentación de ejemplo debería ser procesada correctamente "
        "por el servicio, extrayendo el texto de todas las diapositivas."
    )

    prs.save(output_path)
    print(f"✓ PowerPoint de ejemplo creado: {output_path}")


def create_audio_example_script(output_path: str):
    """Crea un script para generar audio de ejemplo usando text-to-speech."""
    script_content = '''#!/usr/bin/env python3
"""
Script para generar un archivo de audio de ejemplo usando text-to-speech.
Requiere: pip install gtts
"""

try:
    from gtts import gTTS
    import os

    # Texto de ejemplo
    text = """
    Hola, este es un archivo de audio de ejemplo para probar el servicio de transcripción.
    El servicio utiliza el modelo Whisper para convertir audio a texto.

    Este archivo debería ser transcrito correctamente, capturando todas las palabras
    que estoy diciendo en este momento.

    El servicio soporta múltiples formatos de audio como MP3, WAV, M4A, FLAC y otros.

    Gracias por probar el servicio de extracción de texto.
    """

    # Crear audio
    tts = gTTS(text=text, lang='es', slow=False)
    tts.save('audio_example.mp3')
    print("✓ Audio de ejemplo creado: audio_example.mp3")
    print("  Puedes probarlo con: python ../client.py audio_example.mp3")

except ImportError:
    print("Error: gTTS no está instalado")
    print("Instálalo con: pip install gtts")
    print()
    print("Alternativa: Usa cualquier archivo de audio que tengas (.mp3, .wav, etc)")
'''

    with open(output_path, 'w') as f:
        f.write(script_content)

    os.chmod(output_path, 0o755)
    print(f"✓ Script para crear audio de ejemplo: {output_path}")
    print(f"  Ejecuta: cd examples && python generate_audio.py")


def main():
    """Función principal."""
    # Crear directorio de ejemplos
    examples_dir = Path(__file__).parent
    examples_dir.mkdir(exist_ok=True)

    print("Generando archivos de ejemplo...")
    print()

    # Crear archivos de ejemplo
    create_example_pdf(str(examples_dir / "document_example.pdf"))
    create_example_word(str(examples_dir / "document_example.docx"))
    create_example_powerpoint(str(examples_dir / "presentation_example.pptx"))
    create_audio_example_script(str(examples_dir / "generate_audio.py"))

    print()
    print("=" * 60)
    print("Archivos de ejemplo generados exitosamente!")
    print("=" * 60)
    print()
    print("Para probar el servicio:")
    print("  1. Asegúrate de que el servicio esté corriendo:")
    print("     docker-compose up -d")
    print()
    print("  2. Prueba los archivos de ejemplo:")
    print("     python client.py examples/document_example.pdf")
    print("     python client.py examples/document_example.docx")
    print("     python client.py examples/presentation_example.pptx")
    print()
    print("  3. Para generar y probar audio:")
    print("     cd examples && python generate_audio.py")
    print("     python ../client.py audio_example.mp3")
    print()


if __name__ == '__main__':
    main()
