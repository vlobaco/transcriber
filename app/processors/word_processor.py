from docx import Document
import logging

logger = logging.getLogger(__name__)


async def extract_text_from_word(file_path: str) -> str:
    """
    Extrae texto de un archivo Word (.doc, .docx).
    """
    try:
        doc = Document(file_path)
        text = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text.append(paragraph.text)

        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text.append(cell.text)

        result = "\n".join(text)
        logger.info(f"Successfully extracted text from Word document: {len(result)} characters")
        return result

    except Exception as e:
        logger.error(f"Error extracting text from Word document: {str(e)}")
        raise Exception(f"No se pudo extraer texto del documento Word: {str(e)}")
