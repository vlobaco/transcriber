from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import tempfile
import os
from pathlib import Path
import logging

from app.processors.pdf_processor import extract_text_from_pdf
from app.processors.word_processor import extract_text_from_word
from app.processors.powerpoint_processor import extract_text_from_powerpoint
from app.processors.audio_processor import extract_text_from_audio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="File Text Extraction API",
    description="API para extraer texto de archivos PDF, Word, PowerPoint y Audio",
    version="1.0.0"
)

SUPPORTED_EXTENSIONS = {
    '.pdf': extract_text_from_pdf,
    '.docx': extract_text_from_word,
    '.doc': extract_text_from_word,
    '.pptx': extract_text_from_powerpoint,
    '.ppt': extract_text_from_powerpoint,
    '.mp3': extract_text_from_audio,
    '.wav': extract_text_from_audio,
    '.m4a': extract_text_from_audio,
    '.flac': extract_text_from_audio,
    '.ogg': extract_text_from_audio,
    '.aac': extract_text_from_audio,
}


@app.get("/")
async def root():
    return {
        "message": "File Text Extraction API",
        "supported_formats": list(set([ext.replace('.', '').upper() for ext in SUPPORTED_EXTENSIONS.keys()])),
        "endpoints": {
            "/extract": "POST - Upload a file to extract text",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/extract")
async def extract_text(file: UploadFile = File(...)):
    """
    Extrae texto de un archivo subido.

    Formatos soportados:
    - PDF (.pdf)
    - Word (.doc, .docx)
    - PowerPoint (.ppt, .pptx)
    - Audio (.mp3, .wav, .m4a, .flac, .ogg, .aac)
    """

    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato de archivo no soportado. Formatos soportados: {', '.join(SUPPORTED_EXTENSIONS.keys())}"
        )

    temp_file_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            temp_file_path = temp_file.name
            content = await file.read()
            temp_file.write(content)

        logger.info(f"Processing file: {file.filename} ({file_extension})")

        processor = SUPPORTED_EXTENSIONS[file_extension]
        extracted_text = await processor(temp_file_path)

        return JSONResponse(content={
            "filename": file.filename,
            "file_type": file_extension,
            "text": extracted_text,
            "text_length": len(extracted_text)
        })

    except Exception as e:
        logger.error(f"Error processing file {file.filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error procesando el archivo: {str(e)}")

    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
