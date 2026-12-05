# Guía de Contribución

¡Gracias por tu interés en contribuir a **Control IR con Wi-Fi**!

## Cómo colaborar

1. **Reportar errores o proponer mejoras:** Abre un *Issue* describiendo el comportamiento esperado, el hardware o versión de firmware utilizada y los pasos para reproducirlo.
2. **Enviar cambios (*Pull Requests*):**
   - Haz un *fork* del repositorio y crea una rama desde `main`.
   - Realiza cambios acotados y claros (documentación, diseño KiCad, carcasa 3D o firmware ESPHome).
   - **Nunca incluyas credenciales reales** (`secrets.yaml`, `.env`, contraseñas o claves API). Usa siempre `codigo/secrets.yaml.example` o marcadores de posición.
   - Ejecuta las pruebas de integridad antes de enviar tu PR:
     ```bash
     python3 -m unittest discover -s tests -v
     ```
   - Utiliza mensajes de commit descriptivos (preferiblemente siguiendo *Conventional Commits*, por ejemplo `feat:`, `fix:`, `docs:`).
