#!/usr/bin/env python3
"""
Cliente para el API de extracción de texto.
Permite extraer texto de archivos mediante línea de comandos.

Uso:
    python client.py /ruta/al/archivo.pdf
    python client.py /ruta/al/audio.mp3 --output resultado.txt
    python client.py /ruta/al/documento.docx --api-url http://localhost:8000
"""

import argparse
import sys
import os
from pathlib import Path
import requests
from typing import Optional
import json


class TextExtractorClient:
    """Cliente para interactuar con el API de extracción de texto."""

    SUPPORTED_EXTENSIONS = {
        '.pdf', '.docx', '.doc', '.pptx', '.ppt',
        '.mp3', '.wav', '.m4a', '.flac', '.ogg', '.aac'
    }

    def __init__(self, api_url: str = "http://localhost:8000"):
        """
        Inicializa el cliente.

        Args:
            api_url: URL base del API (default: http://localhost:8000)
        """
        self.api_url = api_url.rstrip('/')
        self.extract_endpoint = f"{self.api_url}/extract"

    def check_health(self) -> bool:
        """
        Verifica que el API esté disponible.

        Returns:
            True si el API responde correctamente, False en caso contrario
        """
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            print(f"Error: No se pudo conectar con el API en {self.api_url}", file=sys.stderr)
            print(f"Detalles: {str(e)}", file=sys.stderr)
            return False

    def validate_file(self, file_path: str) -> tuple[bool, Optional[str]]:
        """
        Valida que el archivo exista y sea de un formato soportado.

        Args:
            file_path: Ruta al archivo

        Returns:
            Tupla (es_válido, mensaje_de_error)
        """
        path = Path(file_path)

        if not path.exists():
            return False, f"El archivo no existe: {file_path}"

        if not path.is_file():
            return False, f"La ruta no es un archivo: {file_path}"

        extension = path.suffix.lower()
        if extension not in self.SUPPORTED_EXTENSIONS:
            return False, (
                f"Formato no soportado: {extension}\n"
                f"Formatos soportados: {', '.join(sorted(self.SUPPORTED_EXTENSIONS))}"
            )

        return True, None

    def extract_text(self, file_path: str, verbose: bool = False) -> Optional[dict]:
        """
        Extrae texto de un archivo.

        Args:
            file_path: Ruta al archivo
            verbose: Si es True, muestra información detallada

        Returns:
            Diccionario con la respuesta del API o None si hay error
        """
        # Validar archivo
        is_valid, error_msg = self.validate_file(file_path)
        if not is_valid:
            print(f"Error: {error_msg}", file=sys.stderr)
            return None

        # Verificar que el API esté disponible
        if verbose:
            print(f"Verificando conexión con {self.api_url}...")

        if not self.check_health():
            print("\nAsegúrate de que el servicio esté corriendo:", file=sys.stderr)
            print("  docker-compose up -d", file=sys.stderr)
            return None

        if verbose:
            print("Conexión establecida ✓")
            print(f"Procesando archivo: {file_path}")

        # Enviar archivo al API
        try:
            with open(file_path, 'rb') as f:
                files = {'file': (Path(file_path).name, f)}

                if verbose:
                    print("Enviando archivo al servidor...")

                response = requests.post(
                    self.extract_endpoint,
                    files=files,
                    timeout=300  # 5 minutos de timeout para archivos grandes
                )

                if response.status_code == 200:
                    data = response.json()
                    if verbose:
                        print(f"Texto extraído exitosamente ✓")
                        print(f"Longitud del texto: {data.get('text_length', 0)} caracteres")
                    return data
                else:
                    error_detail = response.json().get('detail', 'Error desconocido')
                    print(f"Error del servidor ({response.status_code}): {error_detail}", file=sys.stderr)
                    return None

        except requests.exceptions.Timeout:
            print("Error: Tiempo de espera agotado. El archivo puede ser muy grande.", file=sys.stderr)
            return None
        except requests.exceptions.RequestException as e:
            print(f"Error de conexión: {str(e)}", file=sys.stderr)
            return None
        except Exception as e:
            print(f"Error inesperado: {str(e)}", file=sys.stderr)
            return None


def main():
    """Función principal del cliente CLI."""
    parser = argparse.ArgumentParser(
        description='Cliente para extraer texto de archivos PDF, Word, PowerPoint y Audio',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  %(prog)s documento.pdf
  %(prog)s audio.mp3 --output transcripcion.txt
  %(prog)s presentacion.pptx --api-url http://192.168.1.100:8000
  %(prog)s archivo.docx --json --output resultado.json
  %(prog)s video.mp4 --verbose

Formatos soportados:
  PDF:        .pdf
  Word:       .doc, .docx
  PowerPoint: .ppt, .pptx
  Audio:      .mp3, .wav, .m4a, .flac, .ogg, .aac
        """
    )

    parser.add_argument(
        'file',
        help='Ruta al archivo a procesar'
    )

    parser.add_argument(
        '--api-url',
        default='http://localhost:8000',
        help='URL del API (default: http://localhost:8000)'
    )

    parser.add_argument(
        '-o', '--output',
        help='Archivo de salida para guardar el texto extraído'
    )

    parser.add_argument(
        '-j', '--json',
        action='store_true',
        help='Mostrar salida completa en formato JSON'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Mostrar información detallada del proceso'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )

    args = parser.parse_args()

    # Crear cliente
    client = TextExtractorClient(api_url=args.api_url)

    # Extraer texto
    result = client.extract_text(args.file, verbose=args.verbose)

    if result is None:
        sys.exit(1)

    # Procesar resultado
    if args.json:
        # Salida en formato JSON
        output_data = json.dumps(result, indent=2, ensure_ascii=False)
    else:
        # Solo el texto extraído
        output_data = result.get('text', '')

    # Guardar o mostrar resultado
    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output_data)
            if args.verbose or not args.json:
                print(f"\nTexto guardado en: {args.output}")
        except Exception as e:
            print(f"Error al guardar archivo: {str(e)}", file=sys.stderr)
            sys.exit(1)
    else:
        # Mostrar en consola
        if not args.verbose:
            print()  # Línea en blanco para separar
        print(output_data)

    sys.exit(0)


if __name__ == '__main__':
    main()
