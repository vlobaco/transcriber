from faster_whisper import WhisperModel
import logging
import os
import torch

logger = logging.getLogger(__name__)

# Singleton para mantener el modelo en memoria
_model = None


def get_whisper_model():
    """
    Obtiene o inicializa el modelo Whisper.
    Usa 'base' por defecto, pero puede configurarse mediante variable de entorno.

    Modelos disponibles y uso aproximado de VRAM:
    - tiny: ~1GB (rápido, menos preciso)
    - base: ~1GB (balanceado)
    - small: ~2GB (buena precisión)
    - medium: ~5GB (muy buena precisión)
    - large-v2: ~10GB (máxima precisión)
    - large-v3: ~10GB (última versión, máxima precisión)

    Para una GPU de 24GB, se recomienda 'large-v3' o 'large-v2'
    Si no hay GPU disponible, se usa CPU automáticamente.
    """
    global _model

    if _model is None:
        model_size = os.getenv("WHISPER_MODEL_SIZE", "base")

        # Detectar dispositivo disponible
        cuda_available = torch.cuda.is_available()
        device = "cuda" if cuda_available else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"

        # Log información del dispositivo
        if cuda_available:
            try:
                gpu_name = torch.cuda.get_device_name(0)
                gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                logger.info(f"GPU detected: {gpu_name} ({gpu_memory:.1f} GB)")
            except Exception as e:
                logger.warning(f"Could not get GPU details: {e}")
        else:
            logger.warning("No GPU detected. Using CPU for inference (this will be slower)")
            logger.info("To use GPU, ensure NVIDIA drivers and CUDA are properly installed")

        logger.info(f"Initializing Whisper model: {model_size} on {device} with {compute_type}")

        try:
            _model = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type,
                download_root="/models"  # Carpeta para cachear modelos en Docker
            )
            logger.info(f"Whisper model loaded successfully on {device}")
        except Exception as e:
            logger.error(f"Error loading model on {device}: {e}")
            if device == "cuda":
                logger.warning("Falling back to CPU due to GPU initialization error")
                device = "cpu"
                compute_type = "int8"
                _model = WhisperModel(
                    model_size,
                    device=device,
                    compute_type=compute_type,
                    download_root="/models"
                )
                logger.info(f"Whisper model loaded successfully on CPU (fallback)")
            else:
                raise

    return _model


async def extract_text_from_audio(file_path: str) -> str:
    """
    Transcribe audio a texto usando Faster Whisper.

    Faster Whisper es una reimplementación de Whisper que es 4x más rápida
    y usa menos memoria que la implementación original de OpenAI.
    """
    try:
        model = get_whisper_model()

        logger.info(f"Starting transcription of audio file: {file_path}")

        whisper_language = os.getenv("WHISPER_LANGUAGE")

        segments, info = model.transcribe(
            file_path,
            beam_size=5,
            language= whisper_language if whisper_language else None,  # None para auto-detección
            vad_filter=True,  # Voice Activity Detection para mejor rendimiento
            vad_parameters=dict(
                min_silence_duration_ms=500
            )
        )

        logger.info(f"Detected language: {info.language} with probability {info.language_probability:.2f}")

        text_parts = []
        for segment in segments:
            text_parts.append(segment.text)

        result = " ".join(text_parts).strip()

        logger.info(f"Successfully transcribed audio: {len(result)} characters")
        return result

    except Exception as e:
        logger.error(f"Error transcribing audio: {str(e)}")
        raise Exception(f"No se pudo transcribir el audio: {str(e)}")
