# ECO-FALOS-AUDIT-001 — FalOS día 57, evaluación funcional realizada por ECO

Una auditoría comparativa de FalOS día 57, probado de verdad en QEMU 8.2.2: arranque, programación dentro del sistema, persistencia, permisos, los 14 programas del reto, red y Tor.

- **Versión publicada:** V1.2 (`ECO-FALOS-AUDIT-001-V1.2.md`), SHA-256 `5f90d0fc44ef9adc66c3f21361e789d94e4aafc255b4a8bd0cfe67b0749a02c3`
- **Versiones anteriores:** V1.0 (`ECO-FALOS-AUDIT-001.md`), V1.1 (`ECO-FALOS-AUDIT-001-V1.1.md`)
- **Informe completo:** `INFORME-FALOS-2026-12-29.md`
- **Registro de publicación:** `PUBLICACION-V1.2.md`

**Qué es:** una evaluación funcional realizada por ECO. No es una auditoría independiente del código de FalOS, ni una certificación de seguridad.

**Resultado en una frase:** en las condiciones documentadas, ninguno de los catorce programas del reto completó su objetivo de ataque; la pantalla falsa del programa `disfraz` sí capturó 16 eventos de teclado cuando se le dio el teclado, y ese límite queda recogido como hallazgo de diseño FALOS-UI-001.

**Capturas:** las capturas de pantalla (`shot*-real.png`) están referenciadas en el inventario de la auditoría por su SHA-256 y se añadirán al repositorio por separado, porque la herramienta de publicación utilizada solo admite archivos de texto. Los registros de serie están en `logs/`.
