# Documentación Técnica: Sistema de Control Infrarrojo Unificado (ESPHome + Home Assistant)

**Estado:** En producción (operativo y validado)

**Plataforma:** Home Assistant Container + ESPHome (ESP8266)

**Equipos controlados:** Aire Acondicionado Hisense (`DG11J1-91`) y Televisor TCL (protocolo RCA-38)

**Fecha de consolidación:** Diciembre de 2026

---

## 1. Resumen Ejecutivo y Arquitectura

Este proyecto reemplaza los controles remotos físicos de un aire acondicionado Hisense y un televisor TCL por una interfaz móvil centralizada y 100 % local. Un único microcontrolador **ESP8266 (NodeMCU v2)** actúa como puente infrarrojo bidireccional hacia la red local mediante la API nativa cifrada de ESPHome, exponiendo dos dispositivos lógicos independientes dentro de Home Assistant.

La arquitectura se organiza en cuatro capas desacopladas:

| Capa | Componente | Responsabilidad técnica |
| --- | --- | --- |
| **Hardware IoT** | NodeMCU v2 (ESP8266) + emisor IR en `GPIO5` | Generación física de tramas infrarrojas moduladas a 38 kHz con ciclo de trabajo del 50 %. |
| **Firmware** | ESPHome (`codigo/ac-hisense.yaml`) + componente local `whirlpool` | Síntesis de tramas binarias en C++ (lambdas), gestión de estado en RAM para el AC y comunicación cifrada con Home Assistant. |
| **Backend Domótico** | Home Assistant Container (Docker) | Registro de entidades, ejecución de servicios, respaldo de configuración y acceso remoto seguro vía VPN privada. |
| **Interfaz (Frontend)** | Dashboard dedicado `Remotes` con *Universal Remote Card* (HACS) | Controles táctiles ergonómicos optimizados para uso con una mano en celular, configurados como vista predeterminada móvil. |

---

## 2. Especificaciones de Infraestructura y Red

| Elemento | Especificación / Configuración | Notas de implementación |
| --- | --- | --- |
| **Servidor Host** | Host Linux con virtualización / contenedores | Ejecuta los servicios domóticos de forma aislada y ligera. |
| **Instancia Domótica** | Home Assistant Container (`:8123`) | Contenedor dedicado con volumen persistente para `/config`. |
| **Microcontrolador IR** | ESP8266 (`nodemcuv2`), IP local estática (`<IP_DEL_ESP8266>`) | Emisor IR conectado a `GPIO5` (`id: ir_tx`). Actualizable de forma inalámbrica vía OTA. |
| **Entorno de Compilación** | Entorno Linux en `codigo/` | Entorno virtual de Python (`venv`) ejecutando ESPHome `2026.11.2`. |
| **Acceso Remoto** | Túnel VPN privado (*Subnet Router* para la red local) | Tráfico cifrado sin apertura de puertos públicos hacia Home Assistant ni exposición de la interfaz web. |

---

## 3. Arquitectura de Firmware y Protocolos IR (`codigo/ac-hisense.yaml`)

El firmware divide las entidades en dos fichas de dispositivo dentro de Home Assistant: el dispositivo principal **`AC Hisense`** y el sub-dispositivo virtual **`TV TCL`** (`id: dev_tv`, vinculado con `relation: via`).

### 3.1 Motor Infrarrojo del Aire Acondicionado Hisense (`enviar_hisense`)

La entidad `climate` utiliza una versión local del componente `whirlpool` (`codigo/components/whirlpool`, modelo `DG11J1-91`, solo enfriamiento) como interfaz de termostato, pero delega la transmisión real al script C++ `enviar_hisense` mediante el disparador `on_state`.

* **Estructura de trama:** 21 bytes (`s[0..20]`) con cabecera fija `0x83 0x06`, portadora de 38 kHz, pulso inicial de 9000 µs / 4460 µs y tres bloques separados por pausas de 7965 µs.
* **Integridad:** Doble suma de verificación XOR calculada dinámicamente (`s[13]` sobre los bytes `2..12` y `s[20]` sobre los bytes `14..19`).
* **Memoria unificada en RAM (`globals`):** Las variables `quiet_on`, `eco_on`, `fan_level` y `sleep_mode` mantienen coherencia en cada envío para que activar una función no sobrescriba las demás. Las banderas `last_temp` y `last_mode` evitan disparos IR accidentales al iniciar la placa (`-1` en el primer arranque).
* **Lógica de interacción:** Cambiar la velocidad del ventilador desactiva automáticamente `Modo Quiet` para reflejar el comportamiento real del equipo.

**Mapa de comandos y entidades del AC Hisense:**

| Función | Entidad en Home Assistant | Código / Parámetro | Comportamiento |
| --- | --- | --- | --- |
| **Termostato (Temp / Modo)** | `climate.ac_hisense_aire_acondicionado` | `0x02` (Temp) / `0x06` (Modo) | Rango 16–30 °C; modos soportados: `cool`, `dry`, `fan_only`. |
| **Power (Toggle)** | `button.ac_hisense_power_encender_apagar` | `cmd: 0x01` + `power_toggle: true` | Pulso de encendido/apagado (`b2 \|= 0x04`). |
| **Swing Vertical** | `button.ac_hisense_swing_vertical` | `cmd: 0x07` + `swing_toggle: true` | Activa/detiene oscilación vertical (`b2 \|= 0x80`). |
| **Dimmer (Luz Panel)** | `button.ac_hisense_dimmer_luz_panel` | `cmd: 0x00` + `dimmer_toggle: true` | Enciende/apaga el display LED de la unidad (`s[6] = 0xA0`). |
| **Modo Quiet** | `switch.ac_hisense_modo_quiet` | `cmd: 0x0B` (`b14 \|= 0x04`) | Activa o desactiva el funcionamiento silencioso. |
| **Modo Economy** | `switch.ac_hisense_modo_economy` | `cmd: 0x0C` (`b14 \|= 0x20`) | Activa o desactiva el modo ahorro de energía. |
| **Velocidad Ventilador** | `select.ac_hisense_velocidad_ventilador` | `cmd: 0x11` (`fan_level` 0–5) | Opciones: `Auto` y niveles `1 - Baja` hasta `5 - Alta`. |
| **Modo Sleep** | `select.ac_hisense_modo_sleep` | `cmd: 0x03` (`sleep_mode` 0–4) | Opciones: `Off` y curvas `Sleep 1` a `Sleep 4`. |

### 3.2 Motor Infrarrojo del Televisor TCL (`enviar_tcl`)

El script `enviar_tcl` sintetiza tramas del protocolo **RCA-38** de 24 bits: forma una palabra de 12 bits (`0xF00 | cmd`), concatena su complemento bit a bit (`~code12`) y transmite la trama dos veces a 38 kHz (cabecera 4000 µs / 4000 µs, espacio inter-trama de 8200 µs).

**Mapa de códigos hexadecimales verificados (`dev_tv`):**

| Botón | Entidad (`button.tv_tcl_*`) | Código Hex | Uso principal |
| --- | --- | --- | --- |
| **Power** | `button.tv_tcl_power` | `0x2A` | Encendido y apagado del TV. |
| **HDMI 1 (Directo)** | `button.tv_tcl_hdmi_1` | `0xB7` | Salto directo a la entrada HDMI 1 sin abrir menús. |
| **Entradas HDMI** | `button.tv_tcl_entradas_hdmi` | `0xA3` | Despliega el selector general de fuentes. |
| **Cruceta (Arriba / Abajo / Izq / Der)** | `arriba`, `abajo`, `izquierda`, `derecha` | `0x59` / `0x58` / `0x56` / `0x57` | Navegación por menús (con repetición al mantener pulsado). |
| **OK** | `button.tv_tcl_ok` | `0xF4` | Confirmación de selección. |
| **Volver / Home / Configuración** | `volver`, `home`, `configuracion` | `0x27` / `0x08` / `0xCF` | Navegación del sistema operativo del TV. |
| **Volumen (+ / - / Silenciar)** | `subir_volumen`, `bajar_volumen`, `silenciar` | `0x2F` / `0x2E` / `0x3F` | Control de audio (con repetición continua en +/-). |

---

## 4. Diseño de Interfaz de Usuario (Lovelace + HACS)

### 4.1 Gestión de componentes Frontend

* **HACS:** Todos los recursos descargados residen localmente en `/config/www/community/`.
* **Tarjeta utilizada:** **Universal Remote Card** versión **`4.12.1`** (seleccionada por compatibilidad estable con el núcleo de Home Assistant).
* **Navegación móvil:** Se creó un dashboard independiente para los controles y se configuró como **predeterminado únicamente en el dispositivo móvil** (*Settings → Dashboards → Set as default on this device*), preservando `Overview` como vista principal en escritorio.

### 4.2 Decisiones de diseño ergonómico (UI/UX)

* **Control TV TCL (6 filas):**
  * **Fila 1:** `power`, `hdmi1` y `hdmi_menu` agrupados y centrados horizontalmente para ahorrar altura vertical.
  * **Filas 2 a 4 (Cruceta táctil):** Se descartó el componente `type: touchpad` (orientado a gestos de deslizamiento) en favor de cinco botones independientes con identificadores personalizados (`dpad_up`, `dpad_left`, `dpad_ok`, `dpad_right`, `dpad_down`) de `76px` de altura y expansión hasta los bordes laterales, evitando conflictos con los nombres reservados internos de la tarjeta.
  * **Filas 5 y 6:** Botones inferiores expandidos al 100 % del ancho disponible (`flex: 1 1 0`) manteniendo una altura compacta de `50px`, con `hold_action: repeat` en volumen y direcciones.

* **Control AC Hisense (5 filas):**
  * **Fila 1:** Botón circular `ac_power` (renombrado para evitar colisiones con el botón `power` interno de la tarjeta) junto a `Swing` y `Luz` ensanchados a `58px` de altura.
  * **Fila 2:** Controles grandes (`76px`) de temperatura `-` / indicador dinámico en °C (abre `more-info` al tocarlo) / `+`, acotados entre 16 °C y 30 °C mediante plantillas Jinja2.
  * **Fila 3:** Únicamente los tres modos soportados por el hardware (`Frío`, `Seco`, `Ventilar`), eliminando `Auto` para evitar errores de servicio.
  * **Filas 4 y 5:** Interruptores `Quiet` y `Economy` con retroalimentación visual por color de borde e ícono, y selectores cíclicos (`select.select_next` con `cycle: true`) para `Ventilador` y `Sleep`.

---

## 5. Operación, Despliegue OTA y Mantenimiento

### 5.1 Flujo de actualización del firmware (ESPHome)

Toda modificación en `codigo/ac-hisense.yaml` debe pasar por validación de sintaxis antes de desplegarse por Wi-Fi (OTA):

```bash
cd codigo
source venv/bin/activate
esphome config ac-hisense.yaml
esphome run ac-hisense.yaml --device <IP_DEL_ESP8266>
```

Si se agregan, eliminan o renombran entidades en el YAML, recarga la integración en Home Assistant (**Settings → Devices & services → ESPHome → AC Hisense → tres puntos → Reload**) y verifica los `entity_id` resultantes antes de editar las tarjetas. Para depuración en tiempo real:

```bash
esphome logs ac-hisense.yaml --device <IP_DEL_ESP8266>
```

### 5.2 Mantenimiento de Home Assistant y Respaldos

* **Actualizaciones de Home Assistant:** Al operar en modalidad *Container*, se recrea el contenedor con la nueva imagen conservando intacto el volumen `/config`.
* **Respaldos críticos (Regla 3-2-1):**
  * **Firmware:** Respaldar `codigo/` (incluyendo `ac-hisense.yaml`, `secrets.yaml` local y `components/whirlpool/`).
  * **Home Assistant:** Preservar la carpeta `/config` y su subdirectorio oculto `.storage/` (donde residen los dashboards YAML, credenciales e integraciones).

---

## 6. Consideraciones Técnicas, Seguridad y Limitaciones Conocidas

### 6.1 Seguridad y gestión de credenciales

* **Secretos externalizados:** En el repositorio público, `codigo/ac-hisense.yaml` utiliza marcadores de posición (`"x"` / `"x="`). Para uso local, se recomienda definir las credenciales en `codigo/secrets.yaml` (ignorado por Git, usando `codigo/secrets.yaml.example` como plantilla) y referenciarlas con `!secret wifi_ssid`, `!secret wifi_password`, `!secret ota_password` y `!secret api_encryption_key`.
* **Bóveda de contraseñas:** Mantener la clave API de ESPHome, contraseña OTA y credenciales de Home Assistant almacenadas en un gestor de contraseñas cifrado fuera del repositorio.
* **Operación 100 % local de tarjetas Frontend:** *Universal Remote Card* opera localmente siempre que el recurso JavaScript permanezca registrado en **Settings → Dashboards → Resources**.

### 6.2 Limitaciones del control infrarrojo unidireccional

* **Ausencia de telemetría real (Open-Loop):** La comunicación IR es estrictamente unidireccional. Si alguien opera el aire acondicionado con el control físico de fábrica o ocurre un corte eléctrico, Home Assistant no puede consultar el estado físico real del equipo.
* **Persistencia en memoria Flash descartada en la versión estable:** Se probó habilitar `restore_from_flash: true` en el ESP8266 junto con un sensor de estado `Power`, pero se revirtió a memoria volátil en RAM para garantizar una respuesta limpia e inmediata del pulso `Power (Encender - Apagar)`. Al reiniciar el NodeMCU, el termostato sincroniza memoria silenciosamente sin emitir IR para evitar encendidos inesperados.
* **Línea de vista:** El emisor IR en `GPIO5` depende de propagación óptica o rebote; si algún equipo deja de responder esporádicamente, verifica la alineación física del LED o comprueba el destello infrarrojo con la cámara del celular.

### 6.3 Conectividad móvil y red doméstica

* **Bandas Wi-Fi 2.4 GHz y 5 GHz:** Si la app de Home Assistant usa la política de seguridad *Most secure*, los nombres de red (SSID 2.4 GHz y 5 GHz) deben estar registrados en **Home Network** dentro de la app para permitir tráfico local interno.
* **Acceso fuera de casa:** Operar mediante un túnel VPN privado evita abrir puertos en el router y mantiene la superficie de ataque en cero.

---

## 7. Hoja de Ruta (Evolución Recomendada)

1. **Macros de escena (Scripts en Home Assistant):** Crear un botón único *"Modo PC"* que encienda el TV TCL (`0x2A`), aplique un retardo de arranque (`delay`) y cambie automáticamente a `HDMI 1` (`0xB7`).
2. **Retroalimentación ambiental real:** Conectar un sensor I2C (**BME280** o **SHT31**) en los pines GPIO disponibles del mismo NodeMCU para medir temperatura y humedad reales del cuarto, mostrarlas en la tarjeta del aire y habilitar automatizaciones climáticas (ej. activar *Modo Quiet* o ajustar temperatura de madrugada).
3. **Reserva DHCP en el router:** Fijar la dirección MAC del NodeMCU en el router local para asegurar que los comandos OTA y la integración ESPHome mantengan siempre la misma IP tras un corte eléctrico.
4. **Automatizaciones y alertas:** Integrar eventos de Home Assistant con flujos de automatización y notificaciones externas según las necesidades del usuario.
