#!/usr/bin/env python3
"""
Script para probar todos los procesadores del servicio de extracción de texto.
Ejecuta pruebas con archivos PDF, Word, PowerPoint y Audio (si está disponible).
"""

import sys
import os
from pathlib import Path

# Añadir el directorio padre al path para importar el cliente
sys.path.insert(0, str(Path(__file__).parent.parent))

from client import TextExtractorClient


def print_header(text: str):
    """Imprime un encabezado con formato."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def print_result(success: bool, file_type: str, text_length: int = 0):
    """Imprime el resultado de una prueba."""
    status = "✓ ÉXITO" if success else "✗ FALLO"
    if success:
        print(f"{status} - {file_type}: {text_length} caracteres extraídos")
    else:
        print(f"{status} - {file_type}")


def test_file(client: TextExtractorClient, file_path: str, file_type: str) -> bool:
    """
    Prueba la extracción de texto de un archivo.

    Args:
        client: Cliente del API
        file_path: Ruta al archivo
        file_type: Tipo de archivo (para mostrar)

    Returns:
        True si la prueba fue exitosa, False en caso contrario
    """
    if not Path(file_path).exists():
        print(f"  ⚠ Archivo no encontrado: {file_path}")
        return False

    print(f"\n  Probando {file_type}...")
    print(f"  Archivo: {Path(file_path).name}")

    result = client.extract_text(file_path, verbose=False)

    if result:
        text_length = result.get('text_length', 0)
        print_result(True, file_type, text_length)

        # Mostrar un preview del texto
        text = result.get('text', '')
        preview = text[:200] + "..." if len(text) > 200 else text
        print(f"\n  Preview del texto extraído:")
        print(f"  {'-' * 66}")
        for line in preview.split('\n')[:5]:  # Primeras 5 líneas
            print(f"  {line}")
        if len(text) > 200:
            print(f"  ...")
        print(f"  {'-' * 66}")

        return True
    else:
        print_result(False, file_type)
        return False


def main():
    """Función principal."""
    print_header("TEST DE PROCESADORES DE EXTRACCIÓN DE TEXTO")

    # Inicializar cliente
    api_url = os.getenv("API_URL", "http://localhost:8000")
    client = TextExtractorClient(api_url=api_url)

    print(f"\n  API URL: {api_url}")
    print(f"\n  Verificando conexión con el servicio...")

    # Verificar que el servicio esté disponible
    if not client.check_health():
        print("\n  ✗ ERROR: El servicio no está disponible")
        print("\n  Asegúrate de que el servicio esté corriendo:")
        print("    docker-compose up -d")
        sys.exit(1)

    print("  ✓ Servicio disponible")

    # Directorio de ejemplos
    examples_dir = Path(__file__).parent

    # Lista de archivos a probar
    test_files = [
        ("document_example.pdf", "PDF"),
        ("document_example.docx", "Word"),
        ("presentation_example.pptx", "PowerPoint"),
        ("audio_example.mp3", "Audio MP3"),
    ]

    # Resultados
    results = {}

    # Ejecutar pruebas
    print_header("EJECUTANDO PRUEBAS")

    for filename, file_type in test_files:
        file_path = examples_dir / filename
        results[file_type] = test_file(client, str(file_path), file_type)

    # Resumen de resultados
    print_header("RESUMEN DE RESULTADOS")

    total_tests = len([r for r in results.values() if r is not None])
    passed_tests = sum(1 for r in results.values() if r is True)
    failed_tests = sum(1 for r in results.values() if r is False)
    skipped_tests = len(results) - total_tests

    print(f"\n  Total de pruebas: {total_tests}")
    print(f"  ✓ Exitosas: {passed_tests}")
    print(f"  ✗ Fallidas: {failed_tests}")
    if skipped_tests > 0:
        print(f"  ⚠ Omitidas: {skipped_tests}")

    print("\n  Detalle por tipo:")
    for file_type, success in results.items():
        if success is True:
            print(f"    ✓ {file_type}: ÉXITO")
        elif success is False:
            print(f"    ✗ {file_type}: FALLO")
        else:
            print(f"    ⚠ {file_type}: OMITIDO (archivo no encontrado)")

    print("\n" + "=" * 70)

    # Código de salida
    if failed_tests > 0:
        print("\n  ⚠ Algunas pruebas fallaron")
        sys.exit(1)
    elif passed_tests == 0:
        print("\n  ⚠ No se ejecutaron pruebas (archivos de ejemplo no encontrados)")
        print("\n  Genera los archivos de ejemplo con:")
        print("    python examples/create_examples.py")
        sys.exit(1)
    else:
        print("\n  ✓ Todas las pruebas pasaron exitosamente!")
        sys.exit(0)


if __name__ == '__main__':
    main()
