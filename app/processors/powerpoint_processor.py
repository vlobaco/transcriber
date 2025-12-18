from pptx import Presentation
import logging

logger = logging.getLogger(__name__)


async def extract_text_from_powerpoint(file_path: str) -> str:
    """
    Extrae texto de un archivo PowerPoint (.ppt, .pptx).
    """
    try:
        prs = Presentation(file_path)
        text = []

        for slide_number, slide in enumerate(prs.slides, start=1):
            slide_text = []

            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text)

                if shape.has_table:
                    table = shape.table
                    for row in table.rows:
                        for cell in row.cells:
                            if cell.text.strip():
                                slide_text.append(cell.text)

            if slide_text:
                text.append(f"--- Slide {slide_number} ---")
                text.extend(slide_text)
                text.append("")

        result = "\n".join(text)
        logger.info(f"Successfully extracted text from PowerPoint: {len(result)} characters")
        return result

    except Exception as e:
        logger.error(f"Error extracting text from PowerPoint: {str(e)}")
        raise Exception(f"No se pudo extraer texto de la presentación: {str(e)}")
