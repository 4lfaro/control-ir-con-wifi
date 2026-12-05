# Diagrama y Guía de Conexiones: `wifi_ir_carvera`

Este documento resume todas las conexiones eléctricas del proyecto tanto de forma visual como tabular.

## 1. Archivos Visuales Generados
- **Diagrama de Bloques y Buses a Color**: [`previews/wifi_ir_carvera_connections.png`](previews/wifi_ir_carvera_connections.png)
- **Esquemático Oficial KiCad (PDF)**: [`previews/wifi_ir_carvera_schematic.pdf`](previews/wifi_ir_carvera_schematic.pdf)
- **Esquemático Oficial KiCad (SVG)**: [`previews/wifi_ir_carvera_schematic.svg`](previews/wifi_ir_carvera_schematic.svg)
- **Archivo Esquemático Editable (KiCad 10)**: [`wifi_ir_carvera.kicad_sch`](wifi_ir_carvera.kicad_sch)

---

## 2. Diagrama de Flujo de Conexiones (Mermaid)

```mermaid
flowchart LR
    NET_POS_5V(("Red: +5V"))
    C1["C1"] -- "Pin 1" --- NET_POS_5V
    C2["C2"] -- "Pin 2" --- NET_POS_5V
    J_ESP_BOT["J_ESP_BOT"] -- "Pin 15" --- NET_POS_5V
    J_PWR["J_PWR"] -- "Pin 2" --- NET_POS_5V
    R1["R1"] -- "Pin 2" --- NET_POS_5V
    NET_POS_3V3(("Red: +3V3"))
    C3["C3"] -- "Pin 1" --- NET_POS_3V3
    J_ESP_TOP["J_ESP_TOP"] -- "Pin 6" --- NET_POS_3V3
    NET_GPIO5_D1(("Red: GPIO5_D1"))
    J_ESP_TOP["J_ESP_TOP"] -- "Pin 2" --- NET_GPIO5_D1
    R2["R2"] -- "Pin 1" --- NET_GPIO5_D1
    NET_IR_ANODE(("Red: IR_ANODE"))
    D1["D1"] -- "Pin 2" --- NET_IR_ANODE
    R1["R1"] -- "Pin 1" --- NET_IR_ANODE
    NET_IR_CATHODE(("Red: IR_CATHODE"))
    D1["D1"] -- "Pin 1" --- NET_IR_CATHODE
    Q1["Q1"] -- "Pin 3" --- NET_IR_CATHODE
    NET_Q1_BASE(("Red: Q1_BASE"))
    Q1["Q1"] -- "Pin 2" --- NET_Q1_BASE
    R2["R2"] -- "Pin 2" --- NET_Q1_BASE
    NET_GND(("Red: GND"))
    C1["C1"] -- "Pin 2" --- NET_GND
    C2["C2"] -- "Pin 1" --- NET_GND
    C3["C3"] -- "Pin 2" --- NET_GND
    J_ESP_BOT["J_ESP_BOT"] -- "Pin 10" --- NET_GND
    J_ESP_BOT["J_ESP_BOT"] -- "Pin 14" --- NET_GND
    J_ESP_BOT["J_ESP_BOT"] -- "Pin 2" --- NET_GND
    J_ESP_TOP["J_ESP_TOP"] -- "Pin 14" --- NET_GND
    J_ESP_TOP["J_ESP_TOP"] -- "Pin 7" --- NET_GND
    J_PWR["J_PWR"] -- "Pin 1" --- NET_GND
    Q1["Q1"] -- "Pin 1" --- NET_GND
```

---

## 3. Tabla de Conexiones por Red Eléctrica (Nets)

| Red (Net) | Total de Pines | Nodos Conectados (`Componente.Pin`) | Función Principal |
| :--- | :---: | :--- | :--- |
| **`+5V`** | 5 | `C1.1`, `C2.2`, `J_ESP_BOT.15`, `J_PWR.2`, `R1.2` | Riel de 5V DC proveniente de la salida del Buck Converter externo hacia VIN del ESP8266 |
| **`+3V3`** | 2 | `C3.1`, `J_ESP_TOP.6` | Riel lógico y de RF Wi-Fi de +3.3V DC del módulo QA010 ESP8266 V1.0 |
| **`GPIO5_D1`** | 2 | `J_ESP_TOP.2`, `R2.1` | Salida digital D1 (GPIO5) del ESP8266 LoLin V3 para modulación IR (38 kHz) |
| **`IR_ANODE`** | 2 | `D1.2`, `R1.1` | Nodo entre resistencia limitadora R1 (33Ω 1/2W) y ánodo del LED IR D1 (5mm) |
| **`IR_CATHODE`** | 2 | `D1.1`, `Q1.3` | Nodo entre cátodo del LED IR D1 y colector del transistor NPN Q1 (2N3904) |
| **`Q1_BASE`** | 2 | `Q1.2`, `R2.2` | Base del transistor 2N3904 limitada en corriente por R2 (330Ω 1/4W) |
| **`GND`** | 10 | `C1.2`, `C2.1`, `C3.2`, `J_ESP_BOT.10`, `J_ESP_BOT.14`, `J_ESP_BOT.2`, `J_ESP_TOP.14`, `J_ESP_TOP.7`, `J_PWR.1`, `Q1.1` | Referencia común de tierra (0V) y planos de cobre de blindaje/disipación |

---

## 4. Tabla de Pinout Detallado por Componente

| Componente (`Ref`) | Valor | Footprint KiCad | Pin | Red Conectada (`Net`) |
| :--- | :--- | :--- | :---: | :--- |
| **`C1`** | `100uF_16V` | `Capacitor_THT:CP_Radial_D6.3mm_P2.50mm` | **Pin `1`** | **`+5V`** |
| **`C1`** | `100uF_16V` | `Capacitor_THT:CP_Radial_D6.3mm_P2.50mm` | **Pin `2`** | **`GND`** |
| **`C2`** | `100nF` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` | **Pin `1`** | **`GND`** |
| **`C2`** | `100nF` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` | **Pin `2`** | **`+5V`** |
| **`C3`** | `100nF` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` | **Pin `1`** | **`+3V3`** |
| **`C3`** | `100nF` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` | **Pin `2`** | **`GND`** |
| **`D1`** | `IR_LED_5MM` | `LED_THT:LED_D5.0mm_IRBlack` | **Pin `1`** | **`IR_CATHODE`** |
| **`D1`** | `IR_LED_5MM` | `LED_THT:LED_D5.0mm_IRBlack` | **Pin `2`** | **`IR_ANODE`** |
| **`H1`** | `M2.5_Mount` | `MountingHole:MountingHole_2.7mm_M2.5` | — | *(Mecánico / Sin red)* |
| **`H2`** | `M2.5_Mount` | `MountingHole:MountingHole_2.7mm_M2.5` | — | *(Mecánico / Sin red)* |
| **`H3`** | `M2.5_Mount` | `MountingHole:MountingHole_2.7mm_M2.5` | — | *(Mecánico / Sin red)* |
| **`H4`** | `M2.5_Mount` | `MountingHole:MountingHole_2.7mm_M2.5` | — | *(Mecánico / Sin red)* |
| **`J_ESP_BOT`** | `LOLIN_V3_LOWER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `10`** | **`GND`** |
| **`J_ESP_BOT`** | `LOLIN_V3_LOWER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `14`** | **`GND`** |
| **`J_ESP_BOT`** | `LOLIN_V3_LOWER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `15`** | **`+5V`** |
| **`J_ESP_BOT`** | `LOLIN_V3_LOWER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `2`** | **`GND`** |
| **`J_ESP_TOP`** | `LOLIN_V3_UPPER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `14`** | **`GND`** |
| **`J_ESP_TOP`** | `LOLIN_V3_UPPER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `2`** | **`GPIO5_D1`** |
| **`J_ESP_TOP`** | `LOLIN_V3_UPPER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `6`** | **`+3V3`** |
| **`J_ESP_TOP`** | `LOLIN_V3_UPPER` | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` | **Pin `7`** | **`GND`** |
| **`J_PWR`** | `EXT_5V_GND` | `Connector_Wire:SolderWire-1sqmm_1x02_P5.4mm_D1.4mm_OD2.7mm` | **Pin `1`** | **`GND`** |
| **`J_PWR`** | `EXT_5V_GND` | `Connector_Wire:SolderWire-1sqmm_1x02_P5.4mm_D1.4mm_OD2.7mm` | **Pin `2`** | **`+5V`** |
| **`Q1`** | `2N3904` | `Package_TO_SOT_THT:TO-92_Inline_Wide` | **Pin `1`** | **`GND`** |
| **`Q1`** | `2N3904` | `Package_TO_SOT_THT:TO-92_Inline_Wide` | **Pin `2`** | **`Q1_BASE`** |
| **`Q1`** | `2N3904` | `Package_TO_SOT_THT:TO-92_Inline_Wide` | **Pin `3`** | **`IR_CATHODE`** |
| **`R1`** | `33R_0.5W` | `Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal` | **Pin `1`** | **`IR_ANODE`** |
| **`R1`** | `33R_0.5W` | `Resistor_THT:R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal` | **Pin `2`** | **`+5V`** |
| **`R2`** | `330R_0.25W` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | **Pin `1`** | **`GPIO5_D1`** |
| **`R2`** | `330R_0.25W` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | **Pin `2`** | **`Q1_BASE`** |
