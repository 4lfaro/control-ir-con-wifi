# Control IR con Wi-Fi (ESP8266 + ESPHome + Home Assistant)

Sistema de control infrarrojo (IR) unificado y 100 % local diseñado para reemplazar los controles remotos físicos de un aire acondicionado **Hisense** (`DG11J1-91`) y un televisor **TCL** (protocolo RCA-38) mediante una PCB personalizada con **ESP8266**, carcasa impresa en 3D e integración nativa con **ESPHome** y **Home Assistant**.

![Vista general del proyecto](Gemini_Generated_Image_lkk2bvlkk2bvlkk2.jpg)

---

## Estado y Limitaciones

- **Estado actual:** `v1.1.0` — En producción (hardware, PCB, carcasa 3D, firmware ESPHome y arquitectura validados en operación real).
- **Alcance de este repositorio:** Contiene el diseño electrónico completo en **KiCad 10**, archivos de fabricación (Gerbers, taladrado, Pick & Place, salida CNC), vistas previas 3D/esquemáticos, modelos 3D de carcasa (`STL`), firmware completo de **ESPHome** con componente personalizado `whirlpool` (`codigo/`), documentación técnica y pruebas automatizadas de integridad.
- **Limitaciones conocidas:**
  - **Comunicación unidireccional (Open-Loop):** El control infrarrojo no recibe telemetría de vuelta; si se utiliza el control físico original o ocurre un corte eléctrico, el estado en Home Assistant puede desincronizarse.
  - **Estado en RAM:** El firmware opera con estado volátil en memoria RAM (sin `restore_from_flash`) para evitar disparos IR accidentales al reiniciar el microcontrolador.
  - **Línea de vista:** Requiere línea de vista o rebote óptico adecuado entre el LED IR (`D1`, 5 mm) y los receptores de los equipos.
  - **Credenciales sanitizadas:** `codigo/ac-hisense.yaml` incluye marcadores de posición (`"x"` / `"x="`) en `api`, `ota` y `wifi`; antes de compilar debes sustituirlos o referenciar un archivo local `codigo/secrets.yaml` (ignorado por Git, plantilla en `codigo/secrets.yaml.example`).

---

## Arquitectura y Estructura del Proyecto

El sistema se organiza en cuatro capas desacopladas que permiten operación 100 % local y acceso remoto cifrado sin abrir puertos públicos:

```mermaid
flowchart LR
    UI["Dashboard Lovelace<br/>(Universal Remote Card 4.12.1)"] --> HA["Home Assistant Container<br/>(Docker / Proxmox VE)"]
    HA <-->|"API Nativa Cifrada<br/>(Wi-Fi Local / OTA)"| ESP["ESP8266 NodeMCU / LoLin V3<br/>(Firmware ESPHome)"]
    ESP -->|"GPIO5 (D1) @ 38 kHz"| DRV["Etapa de Potencia PCB<br/>(R2 330Ω → Q1 2N3904 → R1 33Ω → LED IR D1)"]
    DRV -.->|"Trama 21 bytes (XOR)"| AC["Aire Acondicionado Hisense"]
    DRV -.->|"Trama 24 bits (RCA-38)"| TV["Televisor TCL"]
```

### Estructura de carpetas

```text
.
├── .github/workflows/ci.yml             # Integración Continua (validación de artefactos en Python 3.12)
├── carcasa/                             # Modelos 3D listos para impresión
│   ├── carcasa.stl                      # Cuerpo principal de la carcasa
│   └── tapa.stl                         # Tapa superior
├── codigo/                              # Firmware ESPHome y componente IR local
│   ├── ac-hisense.yaml                  # Configuración principal (AC Hisense + TV TCL, sanitizado)
│   ├── secrets.yaml.example             # Plantilla de credenciales locales
│   └── components/whirlpool/            # Componente local modificado para termostato DG11J1-91
├── pcb/                                 # Proyecto de hardware en KiCad 10
│   ├── wifi_ir_carvera.kicad_pro        # Archivo de proyecto KiCad
│   ├── wifi_ir_carvera.kicad_sch        # Esquemático editable
│   ├── wifi_ir_carvera.kicad_pcb        # Diseño de placa (layout)
│   ├── wifi_ir_carvera.net              # Netlist eléctrica
│   ├── wifi_ir_carvera_connections.md   # Guía detallada de redes y pinout
│   ├── manufacturing/                   # Paquete de manufactura (Gerbers, .drl, pos_all.csv, .dsn)
│   ├── OUTPUT_PLOT/                     # Salida optimizada para fresado CNC (Carvera)
│   └── previews/                        # Esquemático PDF/SVG, renders 3D PNG y modelo STEP
├── tests/
│   └── test_hardware_artifacts.py       # Pruebas automatizadas de integridad del proyecto
├── Gemini_Generated_Image_lkk2bvlkk2bvlkk2.jpg
├── resumen.md                           # Documentación técnica extendida (firmware, UX, infraestructura)
├── CHANGELOG.md                         # Registro de versiones
├── LICENSE                              # Licencia MIT
└── README.md                            # Este documento
```

---

## Requisitos, Hardware y Stack Tecnológico

### Hardware y Lista de Materiales (BOM)

| Referencia | Valor / Modelo | Encapsulado / Footprint | Función |
| :--- | :--- | :--- | :--- |
| `J_ESP_TOP`, `J_ESP_BOT` | ESP8266 (NodeMCU v2 / LoLin V3) | `PinSocket_1x15_P2.54mm_Vertical` | Microcontrolador Wi-Fi principal (salida IR en `GPIO5` / `D1`) |
| `D1` | LED Emisor IR 5 mm | `LED_D5.0mm_IRBlack` | Emisor infrarrojo modulado a 38 kHz |
| `Q1` | Transistor NPN `2N3904` | `TO-92_Inline_Wide` | Etapa conmutadora de corriente para el LED IR |
| `R1` | `33 Ω` (1/2 W) | Axial `P12.70mm` | Resistencia limitadora de corriente del LED IR desde `+5V` |
| `R2` | `330 Ω` (1/4 W) | Axial `P7.62mm` | Resistencia limitadora de corriente en la base de `Q1` |
| `C1` | `100 µF / 16 V` (Electrolítico) | Radial `D6.3mm_P2.50mm` | Filtrado de picos de corriente en riel `+5V` |
| `C2`, `C3` | `100 nF` (Cerámico) | Disco `P5.00mm` | Desacoplo de alta frecuencia en `+5V` y `+3V3` |
| `J_PWR` | Entrada externa `5V / GND` | Pads de soldadura `1x02` | Alimentación DC regulada (ej. desde Buck Converter externo) |
| `H1`–`H4` | Orificios de montaje `M2.5` | `MountingHole_2.7mm_M2.5` | Sujeción mecánica a la carcasa 3D |

### Software y versiones probadas

- **Diseño PCB:** KiCad `10`
- **Firmware IoT:** ESPHome `2026.11.2` (Python `venv`)
- **Backend Domótico:** Home Assistant Container (Docker)
- **Interfaz Frontend:** Universal Remote Card `4.12.1` (vía HACS)
- **Validación / CI:** Python `3.12` (CI) / `3.14` (local), biblioteca estándar `unittest`

<p align="center">
  <img src="pcb/previews/wifi_ir_carvera_3d_top.png" alt="Vista 3D superior de la PCB" width="48%">
  <img src="pcb/previews/wifi_ir_carvera_3d_bottom.png" alt="Vista 3D inferior de la PCB" width="48%">
</p>

---

## Instalación, Fabricación y Prueba Rápida

### 1. Clonar el repositorio

```bash
git clone https://github.com/4lfaro/control-ir-con-wifi.git
cd control-ir-con-wifi
```

### 2. Verificación rápida (Pruebas automatizadas)

Sin necesidad de hardware físico ni dependencias externas, verifica la integridad de los archivos KiCad, Gerbers, CSV de posicionamiento, STL y documentación:

```bash
python3 -m unittest discover -s tests -v
```

### 3. Fabricación de PCB y Carcasa 3D

- **Fabricación comercial (JLCPCB / PCBWay / similar):** Comprime el contenido de [`pcb/manufacturing/gerbers/`](pcb/manufacturing/gerbers/) en un `.zip` y súbelo a tu fabricante.
- **Fresado CNC (Carvera):** Utiliza los archivos en [`pcb/OUTPUT_PLOT/`](pcb/OUTPUT_PLOT/).
- **Impresión 3D:** Imprime [`carcasa/carcasa.stl`](carcasa/carcasa.stl) y [`carcasa/tapa.stl`](carcasa/tapa.stl) en PLA o PETG.

### 4. Despliegue de Firmware (ESPHome)

Desde el directorio `codigo/`, crea tu entorno virtual, configura tus credenciales (usando [`codigo/secrets.yaml.example`](codigo/secrets.yaml.example) como referencia), valida la configuración y compila/sube por Wi-Fi (OTA):

```bash
cd codigo
python3 -m venv venv
source venv/bin/activate
pip install esphome==2026.11.2
esphome config ac-hisense.yaml
esphome run ac-hisense.yaml --device <IP_DEL_ESP8266>
```

---

## Uso y Protocolos IR (Documentación Clean-Room)

El emisor IR opera con portadora de **38 kHz** desde `GPIO5` (`D1`) excitando la base del transistor `Q1` (`2N3904`):

- **Aire Acondicionado Hisense (`DG11J1-91`):** Tramas de 21 bytes con cabecera `0x83 0x06`, pulso inicial de 9000 µs / 4460 µs, tres bloques separados por pausas de 7965 µs y doble suma de verificación XOR (`s[13]` y `s[20]`). Soporta rango `16–30 °C`, modos `cool`, `dry`, `fan_only`, `Quiet`, `Economy`, `Swing`, `Dimmer`, velocidades `Auto` / `1–5` y curvas `Sleep 1–4`.
- **Televisor TCL (RCA-38):** Tramas de 24 bits construidas a partir de una palabra de 12 bits (`0xF00 | cmd`) seguida de su complemento bit a bit (`~code12`), transmitidas dos veces con cabecera de 4000 µs / 4000 µs y separación de 8200 µs.

Para consultar el mapa completo de entidades de Home Assistant, códigos hexadecimales verificados y diseño de interfaz Lovelace, revisa [resumen.md](resumen.md).

---

## Documentación Adicional y Colaboración

- [Documentación técnica extendida (arquitectura, firmware, UX y operación)](resumen.md)
- [Guía de conexiones eléctricas y pinout de la PCB](pcb/wifi_ir_carvera_connections.md)
- [Esquemático oficial en PDF](pcb/previews/wifi_ir_carvera_schematic.pdf)
- [Registro de cambios (CHANGELOG)](CHANGELOG.md)
- [Guía de contribución](CONTRIBUTING.md)
- [Código de conducta](CODE_OF_CONDUCT.md)

Para reportar errores o proponer mejoras (por ejemplo, integración de sensores I2C como BME280/SHT31 o nuevos protocolos IR), consulta la [Guía de contribución](CONTRIBUTING.md) y abre un *Issue* o *Pull Request* verificando que `python3 -m unittest discover -s tests -v` pase correctamente.

---

## Aviso Legal y Marcas Registradas

Todas las marcas comerciales, nombres de productos y protocolos mencionados (**Hisense**, **TCL**, **Whirlpool**, **Espressif / ESP8266**, **Home Assistant**, **ESPHome**, **KiCad**, **Proxmox**, **Tailscale**, entre otros) pertenecen a sus respectivos propietarios. Este repositorio contiene exclusivamente diseño de hardware propio, documentación técnica de interoperabilidad (*clean-room*) y archivos generados para uso personal y educativo, sin redistribuir firmware propietario ni material protegido de terceros.
