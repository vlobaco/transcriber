# Usar imagen base con CUDA 12.6 para soporte de GPU
FROM nvidia/cuda:12.6.0-runtime-ubuntu22.04

# Evitar prompts interactivos durante la instalación
ENV DEBIAN_FRONTEND=noninteractive

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-dev \
    ffmpeg \
    libsm6 \
    libxext6 \
    pkg-config \
    libavcodec-dev \
    libavformat-dev \
    libavutil-dev \
    libavdevice-dev \
    libavfilter-dev \
    libswscale-dev \
    libswresample-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Establecer directorio de trabajo
WORKDIR /app

# Crear directorio para modelos de Whisper
RUN mkdir -p /models && chmod 777 /models

# Actualizar pip antes de instalar dependencias
RUN pip3 install --no-cache-dir --upgrade pip setuptools wheel

# Copiar requirements y instalar dependencias de Python
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copiar el código de la aplicación
COPY app/ ./app/

# Exponer puerto
EXPOSE 8000

# Variables de entorno para configuración
ENV WHISPER_MODEL_SIZE=large-v3
ENV WHISPER_LANGUAGE=
ENV PYTHONUNBUFFERED=1

# Comando para ejecutar la aplicación
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
