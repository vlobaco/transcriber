import PyPDF2
import pdfplumber
import logging

logger = logging.getLogger(__name__)


async def extract_text_from_pdf(file_path: str) -> str:
    """
    Extrae texto de un archivo PDF usando pdfplumber como método principal
    y PyPDF2 como fallback.
    """
    text = ""

    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        if text.strip():
            logger.info(f"Successfully extracted text using pdfplumber: {len(text)} characters")
            return text.strip()

    except Exception as e:
        logger.warning(f"pdfplumber failed: {str(e)}, trying PyPDF2")

    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        logger.info(f"Successfully extracted text using PyPDF2: {len(text)} characters")
        return text.strip()

    except Exception as e:
        logger.error(f"Error extracting text from PDF: {str(e)}")
        raise Exception(f"No se pudo extraer texto del PDF: {str(e)}")
