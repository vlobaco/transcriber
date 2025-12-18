# File Text Extraction API

[![Python](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![CUDA](https://img.shields.io/badge/CUDA-12.6-green.svg)](https://developer.nvidia.com/cuda-toolkit)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

API REST construida con FastAPI para extraer texto de diferentes tipos de archivos: PDF, Word, PowerPoint y Audio.

## Características

- **Extracción de texto de PDF**: Usando PyPDF2 y pdfplumber
- **Extracción de texto de Word**: Documentos .doc y .docx
- **Extracción de texto de PowerPoint**: Presentaciones .ppt y .pptx
- **Transcripción de Audio**: Archivos .mp3, .wav, .m4a, .flac, .ogg, .aac usando Faster Whisper
- **Soporte GPU/CPU**: Optimizado para GPU NVIDIA pero funciona automáticamente con CPU si no hay GPU disponible
- **Dockerizado**: Listo para despliegue en contenedor

## Requisitos

### Requisitos Mínimos (CPU)
- Docker y Docker Compose
- 4GB RAM mínimo (8GB recomendado)

### Requisitos Recomendados (GPU)
- Docker y Docker Compose
- NVIDIA Docker runtime (para soporte de GPU)
- GPU NVIDIA con al menos 10GB VRAM (recomendado 24GB para modelo large-v3)
- NVIDIA drivers y CUDA instalados

### Configurar NVIDIA Docker Runtime

```bash
# Instalar NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

## Estructura del Proyecto

```
transcriber/
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── processors/
│       ├── __init__.py
│       ├── pdf_processor.py
│       ├── word_processor.py
│       ├── powerpoint_processor.py
│       └── audio_processor.py
├── client.py                 # Cliente CLI para interactuar con el API
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Configuración

### Variables de Entorno

Puedes configurar el comportamiento de la aplicación mediante variables de entorno en [docker-compose.yml](docker-compose.yml):

- `WHISPER_MODEL_SIZE`: Tamaño del modelo Whisper (default: `large-v3`)
  - `tiny`: ~1GB VRAM (rápido, menos preciso)
  - `base`: ~1GB VRAM (balanceado)
  - `small`: ~2GB VRAM (buena precisión)
  - `medium`: ~5GB VRAM (muy buena precisión)
  - `large-v2`: ~10GB VRAM (máxima precisión)
  - `large-v3`: ~10GB VRAM (última versión, recomendado para GPU de 24GB)

- `WHISPER_LANGUAGE`: Idioma para transcripción (default: auto-detección)
  - Ejemplos: `es` (español), `en` (inglés), `fr` (francés)
  - Dejar vacío para auto-detección

## Instalación y Despliegue

### Opción 1: Con GPU (Recomendado para mejor rendimiento)

```bash
# Construir la imagen
docker-compose build

# Iniciar el servicio con GPU
docker-compose up -d

# Ver logs
docker-compose logs -f
```

El servicio detectará automáticamente la GPU y la usará para transcripción de audio.

### Opción 2: Solo CPU (Sin GPU)

Si no tienes GPU o prefieres usar solo CPU:

```bash
# Usar la configuración optimizada para CPU
docker-compose -f docker-compose.cpu.yml build
docker-compose -f docker-compose.cpu.yml up -d

# O editar docker-compose.yml y comentar la sección 'deploy' de GPU
```

**Nota**: El servicio funciona automáticamente con CPU si no detecta GPU disponible. La transcripción de audio será más lenta pero completamente funcional.

### Verificar que el servicio está corriendo

```bash
curl http://localhost:8000/health

# Verificar los logs para confirmar si está usando GPU o CPU
docker-compose logs | grep -i "device\|gpu\|cpu"
```

## Uso

### Opción 1: Cliente CLI (Recomendado)

El proyecto incluye un script de cliente Python que simplifica la interacción con el API.

#### Instalación de dependencias del cliente

```bash
pip install requests
```

#### Ejemplos de uso del cliente

```bash
# Extraer texto de un PDF (muestra en consola)
python client.py documento.pdf

# Transcribir audio y guardar resultado
python client.py audio.mp3 --output transcripcion.txt

# Extraer texto de PowerPoint con información detallada
python client.py presentacion.pptx --verbose

# Guardar resultado completo en JSON
python client.py archivo.docx --json --output resultado.json

# Conectar a un servidor remoto
python client.py archivo.pdf --api-url http://192.168.1.100:8000
```

#### Opciones disponibles

```text
python client.py --help

Argumentos:
  file                  Ruta al archivo a procesar

Opciones:
  --api-url URL         URL del API (default: http://localhost:8000)
  -o, --output FILE     Archivo de salida para guardar el texto
  -j, --json            Mostrar salida completa en formato JSON
  -v, --verbose         Mostrar información detallada del proceso
  --version             Mostrar versión del cliente
```

### Opción 2: Uso directo del API

#### Endpoint Principal: `/extract`

**Método**: POST

**Parámetros**:
- `file`: Archivo a procesar (multipart/form-data)

**Formatos soportados**:
- PDF: `.pdf`
- Word: `.doc`, `.docx`
- PowerPoint: `.ppt`, `.pptx`
- Audio: `.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg`, `.aac`

#### Ejemplos de Uso

##### Con curl

```bash
# Extraer texto de un PDF
curl -X POST "http://localhost:8000/extract" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/ruta/al/archivo.pdf"

# Transcribir audio
curl -X POST "http://localhost:8000/extract" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/ruta/al/audio.mp3"
```

#### Con Python

```python
import requests

url = "http://localhost:8000/extract"

# Abrir archivo
with open("documento.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files)

# Procesar respuesta
if response.status_code == 200:
    data = response.json()
    print(f"Texto extraído ({data['text_length']} caracteres):")
    print(data['text'])
else:
    print(f"Error: {response.status_code}")
    print(response.json())
```

#### Con JavaScript (fetch)

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/extract', {
  method: 'POST',
  body: formData
})
  .then(response => response.json())
  .then(data => {
    console.log('Texto extraído:', data.text);
    console.log('Longitud:', data.text_length);
  })
  .catch(error => console.error('Error:', error));
```

### Respuesta

```json
{
  "filename": "ejemplo.pdf",
  "file_type": ".pdf",
  "text": "Texto extraído del archivo...",
  "text_length": 1234
}
```

### Otros Endpoints

- `GET /`: Información general de la API
- `GET /health`: Health check

## Documentación Interactiva

Una vez que el servicio esté corriendo, puedes acceder a:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Rendimiento y Optimización

### Primera Transcripción
La primera vez que transcribes audio, el modelo Whisper se descarga automáticamente (~3GB para large-v3). Esto puede tomar varios minutos dependiendo de tu conexión.

Los modelos se cachean en un volumen de Docker (`whisper-models`) para reutilización.

### Uso de Memoria

**Con GPU:**
- El modelo `large-v3` usa aproximadamente 10GB de VRAM
- La aplicación puede usar hasta 16GB de RAM (configurable en [docker-compose.yml](docker-compose.yml))
- Para GPU de 24GB, puedes ejecutar el modelo `large-v3` sin problemas

**Con CPU:**
- Modelos más pequeños (`tiny`, `base`, `small`) son más apropiados
- Uso de RAM: ~2-4GB dependiendo del modelo
- Ver [docker-compose.cpu.yml](docker-compose.cpu.yml) para configuración optimizada

### Acelerar Transcripciones

**GPU vs CPU:**
- GPU es aproximadamente 4x más rápido que CPU
- El servicio detecta automáticamente y usa el dispositivo disponible

**Recomendaciones por dispositivo:**
- **GPU**: Usa `large-v3`, `large-v2`, o `medium` para mejor calidad
- **CPU**: Usa `tiny`, `base`, o `small` para velocidad aceptable

**Optimizaciones adicionales:**
- Para archivos cortos (<5 min), considera usar modelos más pequeños
- El parámetro `vad_filter=True` mejora el rendimiento al detectar silencios (ya activado por defecto)

## Troubleshooting

### Error: "Could not load library libcudnn"
Asegúrate de que NVIDIA Docker runtime está instalado y configurado correctamente.

### Error: "CUDA out of memory"
Reduce el tamaño del modelo en [docker-compose.yml](docker-compose.yml):
```yaml
- WHISPER_MODEL_SIZE=medium  # o small
```

### La transcripción es muy lenta
Verifica que estás usando GPU:
```bash
docker-compose logs | grep "device"
# Debería mostrar: "device: cuda"
```

## Detener el Servicio

```bash
# Detener
docker-compose down

# Detener y eliminar volúmenes (incluyendo modelos cacheados)
docker-compose down -v
```

## Desarrollo Local

Si quieres ejecutar sin Docker:

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Archivos de Ejemplo y Pruebas

El proyecto incluye archivos de ejemplo para probar todos los procesadores. Ver [examples/README.md](examples/README.md) para más detalles.

### Generar archivos de ejemplo

```bash
cd examples
pip install -r requirements.txt
python create_examples.py
```

Esto generará:
- `document_example.pdf` - PDF con texto de ejemplo
- `document_example.docx` - Documento Word con texto, tablas y listas
- `presentation_example.pptx` - Presentación PowerPoint
- `generate_audio.py` - Script para generar audio MP3

### Probar todos los procesadores

```bash
# Generar archivos de ejemplo
python examples/create_examples.py

# Generar audio (opcional)
cd examples && python generate_audio.py && cd ..

# Ejecutar pruebas automáticas
python examples/test_all.py
```

### Probar archivos individuales

```bash
python client.py examples/document_example.pdf
python client.py examples/document_example.docx --verbose
python client.py examples/presentation_example.pptx --output resultado.txt
python client.py examples/audio_example.mp3 --json
```

## Licencia

Este proyecto usa las siguientes librerías:
- FastAPI (MIT)
- Faster Whisper (MIT)
- PyPDF2 (BSD)
- python-docx (MIT)
- python-pptx (MIT)

## Contribuciones

Las contribuciones son bienvenidas. Por favor, abre un issue o pull request.
