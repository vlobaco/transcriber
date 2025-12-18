# Archivos de Ejemplo y Pruebas

Este directorio contiene scripts para generar archivos de ejemplo y probar todos los procesadores del servicio.

## Generar Archivos de Ejemplo

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Generar archivos de ejemplo

```bash
python create_examples.py
```

Este script creará:
- `document_example.pdf` - Documento PDF con texto de ejemplo
- `document_example.docx` - Documento Word con texto, tablas y listas
- `presentation_example.pptx` - Presentación PowerPoint con múltiples diapositivas
- `generate_audio.py` - Script para generar audio de ejemplo

### 3. Generar audio de ejemplo (opcional)

```bash
python generate_audio.py
```

Esto creará `audio_example.mp3` usando text-to-speech en español.

## Probar el Servicio

### Opción 1: Prueba Individual

Usa el cliente para probar archivos individuales:

```bash
# Desde el directorio raíz del proyecto
python client.py examples/document_example.pdf
python client.py examples/document_example.docx
python client.py examples/presentation_example.pptx
python client.py examples/audio_example.mp3
```

### Opción 2: Prueba Automática de Todos los Procesadores

Ejecuta el script de prueba automática:

```bash
python test_all.py
```

Este script:
- Verifica que el servicio esté corriendo
- Prueba todos los archivos de ejemplo
- Muestra un preview del texto extraído
- Genera un resumen de resultados

## Estructura de Archivos

```
examples/
├── README.md                      # Este archivo
├── requirements.txt               # Dependencias para generar ejemplos
├── create_examples.py            # Script para generar archivos de ejemplo
├── test_all.py                   # Script para probar todos los procesadores
├── generate_audio.py             # Generado por create_examples.py
├── document_example.pdf          # Generado por create_examples.py
├── document_example.docx         # Generado por create_examples.py
├── presentation_example.pptx     # Generado por create_examples.py
└── audio_example.mp3             # Generado por generate_audio.py
```

## Contenido de los Archivos de Ejemplo

### PDF (document_example.pdf)
- Título y subtítulo
- Múltiples párrafos de texto
- Lista con viñetas
- Diferentes tamaños de fuente

### Word (document_example.docx)
- Títulos jerárquicos (H1, H2, H3)
- Párrafos de texto
- Listas con viñetas
- Tabla con datos
- Diferentes estilos de texto

### PowerPoint (presentation_example.pptx)
- 4 diapositivas
- Slide de título
- Slides con contenido y listas
- Texto en diferentes placeholders

### Audio (audio_example.mp3)
- Texto en español
- Duración aproximada: 30-40 segundos
- Generado con gTTS (Google Text-to-Speech)

## Troubleshooting

### Error: "El servicio no está disponible"

Asegúrate de que el servicio esté corriendo:
```bash
cd ..
docker-compose up -d
```

### Error: "Archivo no encontrado"

Genera los archivos de ejemplo primero:
```bash
python create_examples.py
```

### Error al generar PDF: "reportlab no disponible"

Instala las dependencias:
```bash
pip install -r requirements.txt
```

### Error al generar audio: "gTTS no está instalado"

Instala gTTS:
```bash
pip install gtts
```

O usa cualquier archivo de audio que tengas (.mp3, .wav, etc.).

## Prueba con tus Propios Archivos

Puedes usar el cliente con cualquier archivo que tengas:

```bash
python ../client.py /ruta/a/tu/archivo.pdf
python ../client.py /ruta/a/tu/audio.mp3 --output transcripcion.txt
```

## Variables de Entorno

### API_URL

Puedes especificar una URL diferente para el API:

```bash
API_URL=http://192.168.1.100:8000 python test_all.py
```

O usar la opción `--api-url` del cliente:

```bash
python ../client.py document_example.pdf --api-url http://192.168.1.100:8000
```
