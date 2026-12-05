# Changelog

Todos los cambios notables de este proyecto se documentarán en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

## [1.1.0] - 2026-12-05

### Agregado
- Código fuente completo del firmware ESPHome en `codigo/ac-hisense.yaml` (con credenciales sanitizadas) y componente local `codigo/components/whirlpool/`.
- Plantilla de credenciales `codigo/secrets.yaml.example`.
- Pruebas automatizadas adicionales en `tests/test_hardware_artifacts.py` para validar la presencia e integridad del firmware ESPHome y el componente `whirlpool`.

### Cambiado
- Actualización de `README.md` con la estructura de `codigo/`, instrucciones de entorno virtual/despliegue ESPHome y estado `v1.1.0`.

## [1.0.0] - 2026-12-05

### Agregado
- Diseño completo de PCB en KiCad 10 (`pcb/wifi_ir_carvera.*`) para emisor IR con ESP8266 (NodeMCU/LoLin V3) y etapa de potencia con transistor NPN `2N3904`.
- Archivos de manufactura Gerber, taladrado (`.drl`), archivo de posicionamiento (`pos_all.csv`), Specctra DSN y salida para fresado CNC (`pcb/OUTPUT_PLOT/`).
- Vistas previas de esquemático (PDF/SVG), diagrama de conexiones, renders 3D (superior/inferior) y modelo mecánico STEP en `pcb/previews/`.
- Modelos 3D de carcasa y tapa en formato STL (`carcasa/carcasa.stl`, `carcasa/tapa.stl`).
- Documentación técnica completa (`README.md`, `resumen.md`, `pcb/wifi_ir_carvera_connections.md`).
- Pruebas automatizadas de integridad de artefactos de hardware (`tests/test_hardware_artifacts.py`) y flujo de Integración Continua en GitHub Actions (`.github/workflows/ci.yml`).
- Archivo `.gitignore` y licencia `MIT`.
