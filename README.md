# Word Search Generator (Python Learning Project)

Generador de sopas de letras en **Python** para crear PDFs listos para imprimir/publicar en KDP (Kindle Direct Publishing), ejecutado por linea de comandos (CLI), **sin interfaz visual**.

> Este es un **proyecto de aprendizaje en Python**. El objetivo es practicar arquitectura modular, generacion de PDFs, testing y buenas practicas de organizacion.

## Nota de aprendizaje

Incluye un archivo de notas personales en `notas.md` donde documente conceptos aprendidos durante el proceso.

## Caracteristicas

- Generacion de sopas de letras en grilla configurable.
- Colocacion de palabras en 8 direcciones.
- PDF con portada, instrucciones, puzzles y soluciones.
- Validacion de configuracion JSON.
- Arquitectura modular en `kdp_generator/`.
- Suite de pruebas: unitarias, integracion y property-based (Hypothesis).

## Requisitos

- Python 3.11+
- `pip3`

## Instalacion

```bash
# 1) Clonar repositorio
git clone https://github.com/<tu-usuario>/python-word-search-kdp-generator.git
cd python-word-search-kdp-generator

# 2) Crear entorno virtual
python3 -m venv .venv

# 3) Activar entorno virtual
# macOS/Linux
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

# 4) Instalar dependencias
pip3 install -r requirements.txt
```

## Uso

### Opcion recomendada (wrapper CLI)

```bash
python3 kdp_generator.py config/book.json words/animals.txt
```

### Opcion alternativa (modulo)

```bash
python3 -m kdp_generator.main config/book.json words/animals.txt
```

Salida esperada:

- PDF generado en `output/<tema>/<TITULO>_kdp.pdf`

## Comandos rapidos (Makefile)

```bash
make venv
make install
make test
make run
```

## Estructura del proyecto

```text
word-search-generator/
|- kdp_generator.py
|- kdp_generator/
|  |- main.py
|  |- config_loader.py
|  |- word_loader.py
|  |- font_manager.py
|  |- output_manager.py
|  |- puzzle_generator.py
|  |- pdf_builder.py
|  \- renderers/
|     |- cover.py
|     |- instructions.py
|     |- puzzle.py
|     \- solution.py
|- config/
|  \- book.json
|- words/
|  \- animals.txt
|- tests/
|  |- unit/
|  |- integration/
|  \- property/
|- fonts/
|- archive/
|  \- legacy/
|     |- generator.py
|     \- generate-1.py
|- notas.md
|- Makefile
|- requirements.txt
\- pyproject.toml
```

## Configuracion (`config/book.json`)

```json
{
  "title": "ANIMALES",
  "grid_size": 15,
  "words_per_puzzle": 20,
  "total_puzzles": 100
}
```

## Testing

```bash
python3 -m pytest
```

Por tipo de prueba:

```bash
python3 -m pytest tests/unit
python3 -m pytest tests/integration
python3 -m pytest tests/property
```

## Aprendizajes clave

- Diseno modular en Python con separacion por responsabilidades.
- Manejo de errores y validacion de entrada en CLI.
- Generacion de PDFs con ReportLab.
- Uso combinado de unit tests, integration tests y property-based tests.
- Importancia de documentacion y estructura para presentar un proyecto de aprendizaje con enfoque profesional.

## Mejoras futuras

- Agregar herramientas de calidad (`black`, `ruff`, `mypy`) via `pyproject.toml`.
- Mantener CI en GitHub Actions para ejecutar pruebas automaticamente.
- Agregar opcion de semilla (`--seed`) para reproducibilidad.
- Publicar como paquete instalable con un comando CLI dedicado.

## Estado del proyecto

Proyecto activo de aprendizaje con base tecnica solida y orientado a evolucionar como pieza de portafolio.
