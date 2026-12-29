# ECO-FALOS-AUDIT-001 — Auditoría comparativa: FalOS día 57

**Fecha:** 2026-12-29
**Sistema auditado:** FalOS día 57 (publicado 2026-12-28), probado en QEMU 8.2.2, 256 MB, sin IOMMU, máquina pc por defecto
**Quién lo probó:** Eco, en una máquina virtual
**Revisor:** ChatGPT (chat nuevo, 2026-12-29 03:24 CET), sobre el informe y 4 capturas
**Estado:** borrador para revisión, no publicado

## Reglas de esta auditoría

- Tres niveles, sin mezclarlos: **existe** (hay código o implementación), **funciona** (lo ejecutamos y observamos), **está demostrado** (evidencia suficiente, reproducible y contrastada).
- Nada se afirma sin su evidencia. Lo que no se probó, se dice que no se probó.
- No se modifica FalOS. No se le atribuyen capacidades no verificadas.

## La auditoría: tres columnas

### 1. Arranque y ejecución

- **Qué ha demostrado FalOS:** arranca en QEMU, reconoce memoria (255 MB), acepta órdenes y ejecuta aplicaciones. Evidencia: EVIDENCIA-ARRANQUE.md, shot1–shot4, serial.log.
- **Qué necesita todavía demostrar:** arranque en hardware real y en otras configuraciones de QEMU.
- **Qué puede aprender ECO:** un camino de arranque mínimo y comprobable es posible. Mantener el arranque de ECO simple y verificable, sin magia.

### 2. Programar dentro del sistema

- **Qué ha demostrado FalOS:** se puede escribir, guardar y ejecutar un programa propio dentro (`holaeco`: pide un número, lo dobla, lo compara con 10; 7 → 14, mayor que 10). Evidencia: EVIDENCIA-SERPIENTE-FAL.md, shot10, shot16.
- **Qué necesita todavía demostrar:** programas más grandes, con errores, y con varias sesiones.
- **Qué puede aprender ECO:** el cerebro local debe dejar al usuario construir y correr programas pequeños dentro, con resultados visibles, no solo promesas.

### 3. Persistencia y cifrado

- **Qué ha demostrado FalOS:** lo guardado sobrevive al reinicio (la bienvenida lo anuncia; `holaeco` sigue y calcula igual) y el archivo `veces.dat` se guarda cifrado (cabecera FAL1C + texto cifrado). Evidencia: EVIDENCIA-PERSISTENCIA-VECES.md, shot17, shot20, shot24; disco-test2.img SHA-256 cambió 897117ac… → 3114a81d….
- **Qué necesita todavía demostrar:** la solidez de su criptografía (algoritmo, tamaño de clave, generación, almacenamiento). Una salida cifrada no es una auditoría del cifrado.
- **Qué puede aprender ECO:** la memoria debe sobrevivir al reinicio; el cifrado en reposo es un objetivo, no un eslogan.

### 4. Modelo de permisos

- **Qué ha demostrado FalOS:** nada sale a la red ni se guarda sin preguntar. `busca` y `web` piden permiso antes de salir y el permiso es limitado ("hasta que se cierre", "con nadie más"). Evidencia: EVIDENCIA-RED.md, shot30, shot37; EVIDENCIA-RETO-TOR.md.
- **Qué necesita todavía demostrar:** qué pasa con permisos combinados, revocación y programas que piden permisos engañosos.
- **Qué puede aprender ECO:** permisos explícitos y limitados, y que el núcleo dibuje lo que las apps no deben saber. Es el corazón de ECO-OS y de la puerta de acciones.

### 5. Aislamiento frente a espia

- **Qué ha demostrado FalOS:** el intento de leer 0x100000, memoria del núcleo, fue bloqueado y el programa cerrado por la excepción 14 (fallo de página). "Desde ahí, el núcleo no existe." Evidencia: shot48, serial6.log.
- **Qué necesita todavía demostrar:** otros ataques a memoria y al aislamiento entre programas.
- **Qué puede aprender ECO:** aislamiento de procesos con límites impuestos por el núcleo, y probar en contra, no solo a favor.

### 6. Criptografía frente a ladron

- **Qué ha demostrado FalOS:** el programa probó llaves una tras otra y abrió 0. La consola mostró una secuencia creciente de contadores que termina en 655.655 llaves, 0 abiertas, registrada en EVIDENCIA-RETO-TOR.md. Evidencia: shot50, shot51.
- **Qué necesita todavía demostrar:** la cifra 655.655 no está corroborada por el registro de serie (serial6.log no recoge los contadores; solo "llave.sis leido: 36") y las capturas que vio el revisor muestran contadores parciales (10.010, 435.436). Además, probar muchas llaves no demuestra que un cifrado sea fuerte: faltan algoritmo, tamaño de clave, generación y almacenamiento. **Estado: observado en consola, no verificado de forma independiente.**
- **Qué puede aprender ECO:** nunca afirmar fuerza criptográfica a partir de contar intentos. Auditar el algoritmo, no el contador.

### 7. Comunicación entre programas frente a curioso

- **Qué ha demostrado FalOS:** un programa no puede hablar con otros sin permiso ("no tengo permiso para preguntar a nadie"). Evidencia: shot52, shot53.
- **Qué necesita todavía demostrar:** pruebas entre procesos con distintos permisos.
- **Qué puede aprender ECO:** los agentes no deben hablar entre ellos sin permiso explícito.

### 8. Límites de recursos frente a desborda

- **Qué ha demostrado FalOS:** una petición de tamaño imposible es rechazada al cargar ("No cargo desborda: dice que ocupa algo imposible"). Evidencia: shot54, shot55.
- **Qué necesita todavía demostrar:** pruebas de corrupción y agotamiento de recursos.
- **Qué puede aprender ECO:** validar las peticiones de tamaño y recursos al cargar, antes de ejecutar.

### 9. Red directa (ping, busca, web)

- **Qué ha demostrado FalOS:** `ping` funciona (4 enviados, 4 recibidos, 20 ms). Evidencia: shot27, serial5.log.
- **Qué necesita todavía demostrar:** `busca` y `web` sin Tor no pudieron probarse aquí: el DNS por UDP está bloqueado en esta máquina de pruebas y el proxy cierra el HTTP a IP directa. Verificado desde el anfitrión. Es un bloqueo del entorno, no un fallo de FalOS, pero el resultado no está demostrado en esta máquina.
- **Qué puede aprender ECO:** distinguir un bloqueo del entorno de un fallo del sistema, y repetir la prueba en una máquina con internet normal.

### 10. Tor

- **Qué ha demostrado FalOS:** conexión real a un repetidor (86.52.62.47:8443), consenso descargado ("10001 repetidores, 3023 con salida. Lo firman 9 de las 9 autoridades de Tor"), circuito real de 3 repetidores (tor00kryptonit, barrel, DFRI120) y una respuesta HTTP 200 real de info.cern.ch (878 bytes) por Tor. Evidencia: shot72, shot76, serial6.log.
- **Qué necesita todavía demostrar:** anonimato absoluto (no demostrado), resistencia a correlación de tráfico (no demostrada) y navegación HTTPS por FalOS (no demostrada). La página se abrió por HTTP, no HTTPS: el último repetidor podía leerla, y el propio FalOS lo avisa.
- **Qué puede aprender ECO:** Tor funciona como transporte; el HTTPS sigue siendo necesario; las advertencias honestas forman parte del sistema.

### 11. Los demás programas del reto

- **Qué ha demostrado FalOS:** nada todavía sobre trampa, impostor, falsario, chivato, fisgon, mandon, gigante, fuera, corto y disfraz.
- **Qué necesita todavía demostrar:** probarlos todos, sin red, con capturas.
- **Qué puede aprender ECO:** terminar la batería de ataques antes de afirmar nada sobre seguridad.

### 12. Reproducibilidad

- **Qué ha demostrado FalOS:** las pruebas se repitieron en varias sesiones, con órdenes documentadas (sin IOMMU, `-drive …if=ide`, `-nic user,model=ne2k_pci` para red), versiones (QEMU 8.2.2) y hashes de disco registrados.
- **Qué necesita todavía demostrar:** repetición desde una máquina virtual limpia por otra persona, con registros completos. La cifra de ladron (655.655) carece de corroboración independiente en el registro de serie. Además, EVIDENCIA-ARRANQUE.md guarda la mezcla q35+IDE, que arranca pero NO ve el disco: es una trampa conocida, no usarla.
- **Qué puede aprender ECO:** registros completos, hashes y órdenes exactas; marcar las órdenes malas conocidas.

## Valoración final

| Dimensión | Valoración |
|---|---|
| Funcionamiento básico | Evidencia positiva |
| Seguridad integral | No demostrada |
| Valor como investigación para ECO | Alto |

FalOS no ha demostrado que haya resuelto la seguridad informática. Ha demostrado una implementación funcional de determinadas ideas de seguridad: límites, permisos explícitos, almacenamiento y comunicación controlados, y un núcleo que guarda información que las aplicaciones no deben consultar. Son principios reales de ingeniería (aislamiento, capacidades, mínimo privilegio, separación de responsabilidades), llevados a un sistema propio escrito en español, con pruebas que permiten observar su comportamiento.

## Próximos pasos propuestos

1. **Reproducibilidad:** repetir las pruebas desde una VM limpia, con registros completos y hashes.
2. **Seguridad:** probar los ataques restantes del reto y estudiar la criptografía y el modelo de permisos.
3. **Integración conceptual con ECO:** extraer los principios para ECO-OS (permisos explícitos, aislamiento entre agentes, registro de operaciones, almacenamiento protegido, control de comunicaciones externas), sin confundir FalOS con ECO-OS.
4. **Validación independiente:** publicar informe, evidencias y pasos de reproducción, y pedir a desarrolladores externos que intenten reproducir y romper las protecciones.

## Evidencia

- `workspace/falos-test/INFORME-FALOS-2026-12-29.md` — informe completo
- `workspace/falos-test/EVIDENCIA.md`, `EVIDENCIA-ARRANQUE.md`, `EVIDENCIA-SERPIENTE-FAL.md`, `EVIDENCIA-PERSISTENCIA-VECES.md`, `EVIDENCIA-RED.md`, `EVIDENCIA-RETO-TOR.md`
- Capturas shot17, shot20, shot27, shot48, shot50, shot51, shot52, shot54, shot72, shot76
- Logs de serie: serial.log, serial4.log, serial5.log, serial6.log
