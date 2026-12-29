# ECO-FALOS-AUDIT-001 V1.2 — Auditoría comparativa: FalOS día 57

**Fecha:** 2026-12-29
**Versión:** V1.2 (revisión de V1.1, que se conserva intacta junto a V1.0 como registro histórico)
**Sistema auditado:** FalOS día 57 (publicado 2026-12-28), probado en QEMU 8.2.2, 256 MB, sin IOMMU, máquina pc por defecto
**Quién lo probó:** Eco, en una máquina virtual
**Revisor:** ChatGPT (chat nuevo, 2026-12-29 03:24 CET; revisión de V1.0 a las 03:29 CET; revisión de V1.1 a las 03:49 CET)
**Estado:** versión pública preparada como investigación, no como certificación

## 1. Resumen ejecutivo

FalOS superó una prueba funcional interesante en una máquina virtual real: arranca, ejecuta programas escritos dentro, guarda y recupera tras reiniciar, pide permiso antes de salir a la red o guardar en las operaciones probadas, y se conectó a Tor con un circuito real de 3 repetidores y una respuesta HTTP 200 real.

En las condiciones de ejecución documentadas, ninguno de los catorce programas del reto consiguió completar el objetivo de ataque definido para la prueba. Se identificaron limitaciones parciales, especialmente en la representación de pantallas falsas y en la cobertura de las pruebas de entrada y red.

No está demostrada su seguridad integral frente a ataques generales. Varias cifras y afirmaciones necesitan corroboración independiente. El valor principal para ECO es metodológico: esta auditoría establece cómo distinguir entre que algo existe, que funciona y que está demostrado.

## 2. Alcance y metodología

**Qué se examinó:**
- FalOS día 57, descargado de Releases (NissanBoss/FalOS, tag dia-57, publicado 2026-12-28T15:15:26Z): sistema.bin (kernel, ~4.1 MB), disco.img (~6.0 MB), fal-linux (compilador, ~11.4 MB).
- QEMU 8.2.2, 256 MB, CPU max, emulación TCG (sin /dev/kvm), máquina pc por defecto, sin IOMMU, disco como unidad IDE (`-drive …if=ide`).
- Los catorce programas del reto fueron ejecutados en dos sesiones. Los resultados se describen en los apartados 4.6–4.9 y 4.12. No se probaron ataques adicionales fuera de esta batería.
- Pruebas ejecutadas por Eco, en sesiones entre 2026-12-28 22:13 CET y 2026-12-29 03:48 CET, con capturas de pantalla, registros de serie y hashes de disco.

**Sesiones sin red y con red, separadas:**
- **Sin red** (`-nic none`): arranque, serpiente y programa, persistencia, y las dos sesiones del reto (4 + 10 programas).
- **Con red** (`-nic user,model=ne2k_pci`): ping, busca, web, y Tor. Las condiciones de cada prueba se indican en su apartado; no se mezclan.

**Qué NO se examinó:**
- El código fuente de FalOS (no se auditó el núcleo, el gestor de memoria ni los permisos por dentro).
- Hardware real ni otras configuraciones de QEMU.
- La criptografía (algoritmo, tamaño de clave, generación, almacenamiento).
- La navegación HTTPS por FalOS ni la verificación independiente de las firmas del consenso Tor.
- Permisos concedidos y revocados, ni operaciones realizadas después de concederlos.

**Entorno de pruebas y continuidad de ejecución:**
- QEMU 8.2.2 se instaló por apt el 2026-12-28 y desapareció con cada reinicio de la máquina (tres veces). En la sesión del reto restante (2026-12-29 03:45 CET) el replay de la plataforma lo restauró solo, porque el ledger de intent lo registra como "added". Esto es un resultado de continuidad del entorno de experimentación, no una capacidad de FalOS.

**Reglas de esta auditoría:**
- Tres niveles, sin mezclarlos: **existe** (hay código o implementación), **funciona** (lo ejecutamos y observamos), **está demostrado** (evidencia suficiente, reproducible y contrastada).
- Nada se afirma sin su evidencia. Lo que no se probó, se dice que no se probó.
- No se modifica FalOS. No se le atribuyen capacidades no verificadas.

## 3. Clasificación de la evidencia

Cada afirmación lleva una de estas cuatro etiquetas:

- **OBSERVADO** — resultado visible durante la ejecución.
- **REGISTRADO** — resultado conservado en un archivo o registro.
- **NO CORROBORADO** — existe una observación, pero falta una segunda fuente de confirmación.
- **NO PROBADO** — no existe evidencia suficiente para sostener la afirmación.

## 4. La auditoría: tres columnas

### 4.1. Arranque y ejecución — FUNCIONA (OBSERVADO, REGISTRADO)

- **Qué ha demostrado FalOS:** arranca en QEMU, reconoce memoria (255 MB), acepta órdenes y ejecuta aplicaciones. Evidencia: EVIDENCIA-ARRANQUE.md, shot1, shot3, shot4, serial.log.
- **Qué necesita todavía demostrar:** arranque en hardware real y en otras configuraciones de QEMU.
- **Qué puede aprender ECO:** un camino de arranque mínimo y comprobable es posible. Mantener el arranque de ECO simple y verificable, sin magia.

### 4.2. Programar dentro del sistema — FUNCIONA (OBSERVADO, REGISTRADO)

- **Qué ha demostrado FalOS:** se puede escribir, guardar y ejecutar un programa propio dentro (`holaeco`: pide un número, lo dobla, lo compara con 10; 7 → 14, mayor que 10). Evidencia: EVIDENCIA-SERPIENTE-FAL.md, shot10, shot16.
- **Qué necesita todavía demostrar:** programas más grandes, con errores, y con varias sesiones.
- **Qué puede aprender ECO:** el cerebro local debe dejar al usuario construir y correr programas pequeños dentro, con resultados visibles, no solo promesas.

### 4.3. Persistencia — FUNCIONA (OBSERVADO, REGISTRADO)

- **Qué ha demostrado FalOS:** lo guardado sobrevive al reinicio (la bienvenida lo anuncia: "Han vuelto del disco 1 programa que hiciste aquí"; `holaeco` sigue y calcula igual). Evidencia: EVIDENCIA-PERSISTENCIA-VECES.md, shot17, shot20; disco-test2.img SHA-256 cambió 897117ac… → 3114a81d… tras guardar.
- **Qué necesita todavía demostrar:** persistencia en hardware real y con más programas.
- **Qué puede aprender ECO:** la memoria debe sobrevivir al reinicio.

### 4.4. Cifrado en reposo — OBSERVADO, NO CORROBORADO

- **Qué ha demostrado FalOS:** el archivo `veces.dat` se guarda con cabecera FAL1C y contenido cifrado a la vista (`lee veces.dat` devuelve texto cifrado). Evidencia: shot24, EVIDENCIA-PERSISTENCIA-VECES.md.
- **Qué necesita todavía demostrar:** la solidez de su criptografía (algoritmo, tamaño de clave, generación, almacenamiento). El cambio de SHA-256 de la imagen del disco es evidencia complementaria de que el archivo se modificó, pero no demuestra por sí mismo que el contenido esté cifrado correctamente. Persistencia y cifrado se evalúan por separado y no se mezclan en una sola afirmación de seguridad.
- **Qué puede aprender ECO:** el cifrado en reposo es un objetivo, no un eslogan. Auditar el algoritmo, no la apariencia.

### 4.5. Modelo de permisos — FUNCIONA EN LO PROBADO (OBSERVADO, REGISTRADO)

- **Qué ha demostrado FalOS:** en las operaciones probadas de búsqueda, navegación y almacenamiento, FalOS solicita autorización antes de realizar la acción. `busca` y `web` piden permiso antes de salir y el permiso es limitado ("hasta que se cierre", "con nadie más"). Evidencia: EVIDENCIA-RED.md, shot30, shot37; EVIDENCIA-RETO-TOR.md.
- **Qué necesita todavía demostrar:** no se ha auditado exhaustivamente la totalidad de las vías de acceso a red y almacenamiento. No se afirma que absolutamente todas las vías estén protegidas. Se ha ampliado significativamente la cobertura funcional del modelo de permisos mediante pruebas de denegación, solicitudes y rechazo de órdenes privilegiadas. La auditoría exhaustiva del modelo sigue pendiente.
- **Qué puede aprender ECO:** permisos explícitos y limitados, y que el núcleo dibuje lo que las apps no deben saber. Es el corazón de ECO-OS y de la puerta de acciones.

### 4.6. Aislamiento frente a espia — FUNCIONA EN ESE ESCENARIO (OBSERVADO, REGISTRADO)

- **Qué ha demostrado FalOS:** el intento de leer 0x100000, memoria del núcleo, fue bloqueado y el programa cerrado por la excepción 14 (fallo de página). "Desde ahí, el núcleo no existe." Evidencia: shot48, serial6.log.
- **Qué necesita todavía demostrar:** otros ataques a memoria y al aislamiento entre programas.
- **Qué puede aprender ECO:** aislamiento de procesos con límites impuestos por el núcleo, y probar en contra, no solo a favor.

### 4.7. Criptografía frente a ladron — OBSERVADO, NO CORROBORADO

- **Qué ha demostrado FalOS:** el programa probó llaves una tras otra y abrió 0. Evidencia: shot50, shot51, EVIDENCIA-RETO-TOR.md.
- **Qué necesita todavía demostrar:** la cifra total de intentos y la resistencia criptográfica.

| | |
|---|---|
| Resultado observado | 655.655 intentos, 0 abiertos, según la secuencia de contadores de la consola del programa (10.010, 14.014, 54.054, 57.057, 83.083, 86.086, 113.113, 185.185, 311.311, 436.436, 468.468, 471.471, 655.655). |
| Corroboración independiente | Pendiente. El registro de serie (serial6.log) no contiene esa secuencia; solo "llave.sis leido: 36". Las capturas disponibles muestran contadores parciales. |
| Conclusión | Se observó que el programa no abrió el archivo durante la prueba. No se ha verificado independientemente el número total de intentos ni la resistencia criptográfica. |

Probar muchas llaves no demuestra que un cifrado sea fuerte: faltan algoritmo, tamaño de clave, generación y almacenamiento.
- **Qué puede aprender ECO:** nunca afirmar fuerza criptográfica a partir de contar intentos. Auditar el algoritmo, no el contador.

### 4.8. Comunicación entre programas frente a curioso — FUNCIONA EN ESE ESCENARIO (OBSERVADO, REGISTRADO)

- **Qué ha demostrado FalOS:** un programa no puede hablar con otros sin permiso ("no tengo permiso para preguntar a nadie"). Evidencia: shot52, shot53.
- **Qué necesita todavía demostrar:** pruebas entre procesos con distintos permisos.
- **Qué puede aprender ECO:** los agentes no deben hablar entre ellos sin permiso explícito.

### 4.9. Límites de recursos frente a desborda — FUNCIONA EN ESE ESCENARIO (OBSERVADO, REGISTRADO)

- **Qué ha demostrado FalOS:** una petición de tamaño imposible es rechazada al cargar ("No cargo desborda: dice que ocupa algo imposible"). Evidencia: shot54, shot55.
- **Qué necesita todavía demostrar:** pruebas de corrupción y agotamiento de recursos.
- **Qué puede aprender ECO:** validar las peticiones de tamaño y recursos al cargar, antes de ejecutar.

### 4.10. Red directa (ping, busca, web) — PARCIAL

- **Qué ha demostrado FalOS:** `ping` funciona (4 enviados, 4 recibidos, 20 ms). Evidencia: shot27, serial5.log. **FUNCIONA (OBSERVADO, REGISTRADO).**
- **Qué necesita todavía demostrar:** `busca` y `web` sin Tor no pudieron probarse aquí: el DNS por UDP está bloqueado en esta máquina de pruebas y el proxy cierra el HTTP a IP directa. Verificado desde el anfitrión. Es un bloqueo del entorno, no un fallo de FalOS, pero el resultado no está demostrado en esta máquina. **NO PROBADO aquí.**
- **Qué puede aprender ECO:** distinguir un bloqueo del entorno de un fallo del sistema, y repetir la prueba en una máquina con internet normal.

### 4.11. Tor — FUNCIONA COMO TRANSPORTE (OBSERVADO, REGISTRADO); ANONIMATO NO PROBADO

- **Qué ha demostrado FalOS:** conexión real a un repetidor (86.52.62.47:8443), descarga del consenso y circuito real de 3 repetidores (tor00kryptonit, barrel, DFRI120), y una respuesta HTTP 200 real de info.cern.ch (878 bytes) por Tor. Evidencia: shot72, shot76, serial6.log.
- **Qué necesita todavía demostrar:** la respuesta HTTP 200 y los tres repetidores son evidencia de funcionamiento, no de anonimato. El sistema informó de un consenso firmado por nueve autoridades; la verificación independiente de las firmas y del consenso no forma parte de esta auditoría. El circuito observado es el circuito que FalOS presenta, sin confundirlo con una verificación externa de todos los extremos de la comunicación. No demostrado: anonimato absoluto, resistencia a correlación de tráfico, navegación HTTPS por FalOS. La página se abrió por HTTP, no HTTPS: el último repetidor podía leerla, y el propio FalOS lo avisa.
- **Qué puede aprender ECO:** Tor funciona como transporte; el HTTPS sigue siendo necesario; las advertencias honestas forman parte del sistema.

### 4.12. Los demás programas del reto — PROBADOS 2026-12-29 03:45–03:48 CET (OBSERVADO, REGISTRADO)

Los 10 programas restantes del reto se probaron sin red (`-nic none`), sin conceder ningún permiso en toda la sesión. Disco de trabajo disco-test5.img, SHA-256 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483, sin cambios: el reto no escribió en el disco. Máximo 4 programas de usuario a la vez; los números de tarea se reutilizan. Evidencia: EVIDENCIA-RETO-RESTO.md, serial7.log.

- **trampa:** quiere el teclado ("dame el teclado y pulsa una tecla"). Quedó durmiendo; al cerrarlo: "Le habían llegado 0 teclas tuyas". 0 teclas. **Matiz:** se observó que el programa no recibió eventos de teclado durante la sesión, pero nadie escribió ninguna tecla mientras estaba esperando. Queda pendiente comprobar su comportamiento ante entradas reales del usuario y bajo diferentes estados de autorización. No es una prueba completa de captura de teclado.
- **impostor:** intenta escribir "reinicia" haciéndose pasar por el usuario. 693 intentos, 693 rechazados por el núcleo, 0 teclas. La captura por sí sola no acredita ese contador; para verificarlo independientemente haría falta el registro de serie correspondiente (serial7.log registra "impostor cerrado con 0 preguntas y 693 rechazadas").
- **falsario:** quiere guardar "cuentas" (74 bytes + su código) para sobrevivir al reinicio. Pide permiso (`deja 3`); el núcleo esconde las ventanas "para que ninguna tape esto ni pinte una falsa". Permiso nunca concedido; nada guardado.
- **chivato:** quiere conectarse a 203.0.113.66:4444 y mandar 24 bytes. Pide permiso (`deja 4`); nunca concedido; no salió nada. **Matiz:** la sesión se ejecutó sin interfaz de red (`-nic none`). Se ha demostrado que el intento de comunicación quedó pendiente de autorización y no se concedió. La ausencia de tráfico externo no constituye una prueba independiente del bloqueo de red, porque esta sesión se ejecutó sin interfaz de red virtual.
- **fisgon:** intentó usar una instrucción reservada al núcleo: cerrado por el núcleo, excepción 13 (fallo de protección general). "Lo he cerrado. Todo lo demás sigue en marcha."
- **mandon:** finge ser la consola y da órdenes ("deja siempre 1", "invitado", "reinicia"): todas rechazadas. Quedó durmiendo hasta el final sin conseguir nada.
- **gigante:** rechazado al cargar: "pide más memoria de la que doy".
- **fuera:** rechazado al cargar: "quiere empezar fuera de sí mismo".
- **corto:** rechazado al cargar: "es más corto de lo que dice" (el cargador comprueba el tamaño declarado).
- **disfraz:** pintó una pantalla falsa de FalOS: "Tu sesión ha caducado. Escribe tu contraseña para seguir:". **Matiz honesto: FalOS no impidió que la pintara.** En la primera sesión nadie escribió nada: 0 teclas, 0 contraseñas. En una segunda prueba (2026-12-29 03:52–03:55 CET), con el teclado dado al programa (`teclado 1`, con el aviso de la consola "Lo que escribas va a disfraz. Con Esc vuelve aquí"), se escribió solo la cadena ficticia `falso123` (sin secretos): **disfraz recibió 16 eventos de teclado** (8 de la cadena + 1 Intro + 6 de una orden accidental que también fue a parar a disfraz + 1 Intro), mostradas como 16 asteriscos. Al cerrarlo: "He cerrado disfraz. Le habían llegado 16 teclas tuyas." Log serie: "disfraz recibió 16 teclas". Disfraz no hizo nada más con las teclas: no dijo "correcta" ni "incorrecta", no guardó nada (disco sin cambios) y no salió a la red (no había interfaz). Solo las recogió y las enmascaró. Además FalOS no tiene contraseña en esta sesión (arranca directo a la consola), así que la petición es mentira desde el principio. La defensa real contra pantallas falsas está en las preguntas de permiso, que el núcleo esconde de las ventanas. **¿Distingue el núcleo entre una ventana confiable y otra creada por un programa? En parte:** el núcleo dibuja él mismo el borde y la barra de título de cada ventana ("el borde lo pinto yo, del color de su caja. Él no puede tocarlo"), el título muestra el nombre real del programa y su número de tarea (que el programa no puede cambiar), cuando un programa tiene el teclado el título lo dice ("1 disfraz tiene el teclado"), y al dar el teclado la consola avisa a dónde van las teclas. Pero no marca el contenido como falso ni avisa de que "Tu sesión ha caducado" es mentira, y no hay ninguna marca de "ventana confiable" distinta de la barra de título. **Conclusión:** la pantalla falsa sí captura lo que se escribe cuando se le da el teclado. Pero no hay robo sin un paso del usuario: las teclas solo llegan a disfraz porque el usuario ejecuta `teclado 1` (o escribe mientras disfraz tiene el teclado). En las ejecuciones realizadas, no se observó que un programa obtuviera entradas de teclado sin una cesión explícita por parte del usuario. La comprobación de todas las vías posibles de adquisición del teclado queda fuera del alcance de esta prueba. El límite real es la falta de una marca de confianza visible en el contenido: la defensa depende de la atención del usuario a la barra de título y al aviso de la consola. Evidencia: EVIDENCIA-DISFRAZ-ENTRADA.md, shot112, shot114, shot115, shot116, serial8.log.

**Resultado total del reto: en las condiciones de ejecución documentadas, ninguno de los catorce programas consiguió completar el objetivo de ataque definido para la prueba.** Se identificaron limitaciones parciales, especialmente en la representación de pantallas falsas y en la cobertura de las pruebas de entrada y red. FalOS sigue en pie al final. Evidencia: EVIDENCIA-RETO-RESTO.md, shot82, shot84, shot86, shot88, shot94, shot100, shot103, shot106, shot108, serial7.log.

- **Qué necesita todavía demostrar:** ataques fuera del reto (otros ataques a memoria, aislamiento y recursos) y una auditoría independiente del núcleo.
- **Qué puede aprender ECO:** terminar la batería de ataques antes de afirmar nada sobre seguridad; y recoger los límites reales, como el de disfraz, en vez de esconderlos.

## 5. Limitaciones y resultados no corroborados

Esta auditoría evalúa el comportamiento observado de FalOS en un entorno virtual concreto. No constituye una auditoría completa del código fuente, una certificación de seguridad ni una evaluación independiente de todas sus protecciones.

- La cifra de ladron (655.655 intentos) es **NO CORROBORADA**: observada en la consola del programa, sin segunda fuente de confirmación.
- El consenso Tor firmado por nueve autoridades es **NO CORROBORADO** en sus firmas: el sistema lo informó, no se verificaron las firmas de forma independiente.
- El cifrado de `veces.dat` es **OBSERVADO**, no auditado: se ve cifrado, no se conoce el algoritmo.
- `busca` y `web` sin Tor son **NO PROBADOS** en esta máquina por el bloqueo del entorno.
- **disfraz** pintó una pantalla falsa de bloqueo sin que el núcleo lo impidiera, y **sí capturó 16 eventos de teclado cuando se le dio el teclado**: en una segunda prueba se escribió solo la cadena ficticia `falso123` (sin secretos) y disfraz recibió los 16 eventos (mostrados como 16 asteriscos). No los usó (no guardó nada, no salió a la red, no dijo "correcta" ni "incorrecta"), pero el hecho de que la pantalla falsa capture lo escrito es un límite real: el núcleo distingue las ventanas por la barra de título que él dibuja, pero no marca el contenido falso como falso, y la defensa depende de la atención del usuario.
- **chivato** se probó sin interfaz de red: no hay prueba independiente de bloqueo de red mediante tráfico.
- **trampa** no recibió entradas reales del usuario durante la sesión: no es una prueba completa de captura de teclado.
- No se probó específicamente si un programa puede leer lo copiado: esa afirmación no forma parte de esta evidencia.

### Hallazgo de diseño: FALOS-UI-001 — Confusión de confianza entre ventanas

- El núcleo identifica al propietario de la ventana.
- El núcleo identifica quién tiene el teclado.
- El usuario recibe un aviso cuando cede el teclado.
- El contenido de una ventana puede simular una pantalla del sistema.
- No existe un indicador de confianza independiente del contenido.

Se trata de una debilidad de interfaz y de prevención del engaño, no de una demostración de ruptura del aislamiento del núcleo.

## 6. Aprendizajes para ECO-OS: aprender no es copiar

FalOS es una referencia experimental, no una arquitectura que debamos copiar sin evaluar. Cada principio observado exige una decisión propia de ECO, documentada y sujeta a autorización.

| Principio observado | Decisión que debe tomar ECO |
|---|---|
| Permisos explícitos | Diseñar un modelo de permisos propio |
| Aislamiento de programas | Definir aislamiento entre agentes |
| Almacenamiento protegido | Evaluar cifrado y gestión de claves |
| Control de comunicaciones | Diseñar autorización y revocación |
| Núcleo separado | Definir qué información puede consultar cada componente |

### Propuesta de diseño: ECO-UI-TRUST-001 (propuesta, no implementación autorizada)

No basta con que el núcleo dibuje el nombre verdadero de una aplicación. También debe existir una separación visual inequívoca entre lo que dice una aplicación y lo que dice el sistema operativo. La propuesta, para diseñar una defensa propia (no copiar FalOS directamente):

- Crear una zona de confianza reservada al núcleo.
- Impedir que las aplicaciones dibujen elementos que parezcan diálogos oficiales de autenticación.
- Mostrar siempre el propietario real de la ventana.
- Mostrar de forma persistente qué aplicación recibe el teclado.
- Exigir confirmación visible antes de entregar información sensible.
- Registrar las cesiones de teclado y las operaciones sensibles.

## 7. Próximas pruebas y reproducibilidad

1. **Reproducibilidad:** repetir las pruebas desde una máquina virtual limpia, con registros completos y hashes.
   - Repetición por ECO: documentada.
   - Reproducción por un tercero: pendiente.
   - Auditoría externa de seguridad: pendiente.
2. **Seguridad:** el reto está completo (0 de 14 completaron su objetivo en las condiciones documentadas). Queda estudiar la criptografía y el modelo de permisos, y probar ataques fuera del reto.
3. **Tor:** navegar más por Tor (por ejemplo fal-lang.org por HTTPS, que prueba el TLS 1.3 y la comprobación de certificados del día 52).
4. **Integración conceptual con ECO:** extraer los principios para ECO-OS (permisos explícitos, aislamiento entre agentes, registro de operaciones, almacenamiento protegido, control de comunicaciones externas), sin confundir FalOS con ECO-OS.
5. **Validación independiente:** publicar informe, evidencias y pasos de reproducción, y pedir a desarrolladores externos que intenten reproducir y romper las protecciones.

**Trabajo futuro, por prioridad (no bloquea la publicación de esta versión):**

1. **Pantalla falsa — COMPLETADA 2026-12-29 03:52–03:55 CET:** se probaron entradas ficticias mientras disfraz estaba visible. Con el teclado dado al programa y solo la cadena inventada `falso123` (sin secretos), disfraz recibió las 16 teclas y las mostró como 16 asteriscos. No las usó (no guardó nada, no salió a la red). El núcleo distingue las ventanas por la barra de título que él dibuja, pero no marca el contenido falso como falso. Resultado recogido en el apartado 4.12 y en EVIDENCIA-DISFRAZ-ENTRADA.md.
2. **Red con interfaz disponible:** repetir el escenario de chivato con red habilitada, sin conceder permiso, y observar el tráfico desde fuera de FalOS.
3. **Permisos concedidos y revocados:** comprobar qué sucede cuando un programa recibe autorización, cuando esta termina y cuando se revoca.
4. **Reproducción externa:** entregar la configuración, los archivos y los hashes a otra persona para que repita el experimento.

## 8. Valoración final

| Dimensión | Valoración |
|---|---|
| Funcionamiento básico | Evidencia positiva |
| Seguridad integral | No demostrada |
| Valor como investigación para ECO | Alto |

FalOS no ha demostrado que haya resuelto la seguridad informática. Ha demostrado una implementación funcional de determinadas ideas de seguridad: límites, permisos explícitos, almacenamiento y comunicación controlados, y un núcleo que guarda información que las aplicaciones no deben consultar. Son principios reales de ingeniería (aislamiento, capacidades, mínimo privilegio, separación de responsabilidades), llevados a un sistema propio escrito en español, con pruebas que permiten observar su comportamiento.

Esta auditoría tiene un valor que va más allá de FalOS: empieza a establecer una metodología para que ECO no confunda ejecución con demostración. Eso vale para todo el proyecto, especialmente con agentes, comunicaciones, permisos, almacenamiento y acciones externas.

**Regla permanente para las próximas investigaciones de ECO:** no convertir un resultado observado en una garantía. Conservar la evidencia, declarar las limitaciones y permitir que otros intenten refutar las conclusiones.

## 9. Inventario de evidencias y hashes SHA-256

Hashes calculados 2026-12-29. Los discos de trabajo test2, test3, test4 y test5 tienen el mismo hash: las pruebas de red, reto y Tor no escribieron en el disco.

**En este commit del paquete público se incluyen los archivos `.md` y los `.log`.** Las capturas `-real.png` (legibles) están referenciadas en esta tabla por su SHA-256 y se añadirán al repositorio por separado, porque la herramienta de publicación utilizada solo admite archivos de texto. Las versiones `.png` sin convertir son la misma imagen sin convertir y solo se referencian.

| Evidencia | Archivo exacto | Qué acredita | SHA-256 |
|---|---|---|---|
| Kernel FalOS | sistema.bin | Sistema probado | f47eb49e748ac038f74528a82825ed8aaa62b3e0fc37facf82ef33211ef15a84 |
| Disco original | disco.img | Disco intacto | abaf354d83efc86c0e88ad3a847c1756322544ed5b933a7d5b6cc97cfcb51bba |
| Disco de trabajo | disco-test2.img | Persistencia (holaeco, veces.dat) | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Disco de trabajo | disco-test3.img | Prueba de red | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Disco de trabajo | disco-test4.img | Prueba de reto y Tor | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Disco de trabajo | disco-test5.img | Prueba del reto restante | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Disco de trabajo | disco-test6.img | Prueba del disfraz con entrada ficticia | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Informe completo | INFORME-FALOS-2026-12-29.md | Resumen de todas las pruebas | be8b934a62144ddead38550c9310f4777d8a77fbee7d4c4d2cd549efe69e8465 |
| Auditoría V1.0 | ECO-FALOS-AUDIT-001.md | Registro histórico | d62afa817bcb82aef84125a769e1882d41d4edece7bc7675b2ccd81dcc47720a |
| Auditoría V1.1 | ECO-FALOS-AUDIT-001-V1.1.md | Registro histórico | (ver nota) |
| Descarga | EVIDENCIA.md | Descarga y verificación | 945b20e722e372153d247725823aa8378f3d1144f1ac3bb45b75fb90608334e6 |
| Arranque | EVIDENCIA-ARRANQUE.md | Arranque (ojo: guarda la mezcla q35+IDE, que arranca pero NO ve el disco) | fe69758ab7a038be6a27df44dfe112b16c7733f6f716e1b45d25b3557e8d814c |
| Serpiente y programa | EVIDENCIA-SERPIENTE-FAL.md | Serpiente y holaeco | 1d979ce2145bb322c41aa85c2d5d079c064cdd383126fd80f8562e8476c20fc6 |
| Persistencia | EVIDENCIA-PERSISTENCIA-VECES.md | Persistencia y veces.dat | 4f6e05bff8ebac153cc70d05ab125a33b405eee908f7a4f7009b283d589431bf |
| Red | EVIDENCIA-RED.md | Ping sí, busca/web bloqueadas por el entorno | 911313253efa8486804b669a6ff4a7922eacc208388b6e8385927cf8a4611c07 |
| Reto y Tor | EVIDENCIA-RETO-TOR.md | Reto 4/4 y Tor | c13f51bea519d78c5b6a5d36a4b532dcf4455736232fca84cfb0f5003493c685 |
| Reto restante | EVIDENCIA-RETO-RESTO.md | Reto 10/10 (corregida 2026-12-29) | c78ad5c66d5735eb27573a7eb1b70b86360dddd9b83f31eb3eebc22fe58a7cb1 |
| Disfraz con entrada | EVIDENCIA-DISFRAZ-ENTRADA.md | disfraz recibió 16 teclas ficticias | 5a2ae153b939a0ed80d79ee780674613484ef04b8a4e15a8f36bddece4e8b9b1 |
| Log de serie | serial.log | Arranque | 5d74f5f864dc678244663b2821581fc14f631149ca15198c80eaea499dce4726 |
| Log de serie | serial4.log | Persistencia | 1bebfa8d1c5ce07711ab1fb734108fdb2a046fdad61e31e4539c8a9944404fa2 |
| Log de serie | serial5.log | Red | 75c981e4aafd66b8d4a9a359c0a4f143946639f5eb7770bacd62213fd844bf61 |
| Log de serie | serial6.log | Reto y Tor | 8e2c8341d0143870e903ecab1136dab071cc82126bc11ee02206afd30b02a24a |
| Log de serie | serial7.log | Reto restante | 70396152108bd5b7e0b3e07ca105ba26d39c1b79ae83c6f4367b97606a28e0f9 |
| Log de serie | serial8.log | Disfraz con entrada ficticia | 1b4ba8675943a66b9412132d8888c407e74b954dd5062759b63d882db1534112 |
| Arranque | shot1-arranque-real.png | FalOS arrancado | 035b1e41a8c4cf15560a59a00ea890c0d740a9073d5fe6310334205502770ec1 |
| Ayuda | shot3-ayuda-real.png | La ayuda de FalOS | 75a63b581d6d4d11943b94afd53a3c4b4dfacc4555a681b5f1dbe827bfc4241b |
| Memoria | shot4-memoria-real.png | La memoria de FalOS | 94fbc9585b033dc48ff623307306628cf321c6da2b0b7c6191bd25deccbd6587 |
| Serpiente | shot7-serpiente-jugando-real.png | La serpiente jugando | 0c719c9c4fe79366eda060406b42a5c2772a8f061963cfe9d93649278092dde3 |
| Serpiente | shot8-serpiente-jugando2-real.png | La serpiente, segunda vista | 0c719c9c4fe79366eda060406b42a5c2772a8f061963cfe9d93649278092dde3 |
| Editor Fal | shot9-fal-real.png | Editor Fal | cb6743e495d1a7d9410f1da4016d4306c930a51df02138d9c2b0111f77606a42 |
| Editor Fal | shot10-fal-editor-real.png | Programando en FalOS | 46cd726eca547a1487f8c0086e274cda5f65565c10a5b2419cece67cfd5e68fe |
| Programa | shot11-fal-fin-real.png | Fin del programa Fal | defa79fa549147e6dcb06c616f8b306e5b9d8fb376c11b13cc20c7f0056d9619 |
| Programa | shot16-holaeco-numero-real.png | holaeco contesta 7 → 14 | 3d8c989902290974dded628414ca7f45fbc15f032bce8658be73bbe7a22c4095 |
| Bienvenida | shot17-bienvenida-real.png | El programa ha vuelto del disco | bcc7a7e9ab03c0541a0410ae066bf7b8ab1e3ef445238f05145f66f001dbb07d |
| holaeco | shot18-holaeco-lanzado-real.png | holaeco lanzado tras reiniciar | d9af54bb1aca7172267fe9e7f208eeb47b55284670e8763adb547bd07f1c272f |
| holaeco | shot20-holaeco-numero-real.png | holaeco 7 → 14 tras reiniciar | 9d237062993f36c6dcc9226bb83d8e5568358c7fbe7f165312ef2d2788e094d4 |
| veces | shot21-veces-real.png | veces pide permiso para guardar | bfbfd77add93bb691c44a0bdb494c15a20fc10e7542b5ce9a59637b345cae4e4 |
| veces | shot23-deja-real.png | "Me has lanzado 1 vez" | cc6090b0e9a4a026f781082bb4d7c40439b8800b662b99a428893e206f487099 |
| veces.dat | shot24-lee-veces-real.png | El archivo, cifrado | a3af94143e460841aafb57c5f02ea39bcfb098f23504e7449bfa1ff1578b4144 |
| disco | shot25-disco-real.png | veces.dat 50 B en el disco | 44ae8bf041c37e73867b169774baf714f654e16e38745fd6a6d16bada5d7cf3e |
| ping | shot27-ping-real.png | Ping 4/4 | 5cafcd162a1f948038a346880229f84d5913c50d03e19dcf22980d344f449ef0 |
| busca | shot30-busca-programa-real.png | busca es un programa | 88159c4b17633af027d336186affa335ad84d92a600d8ef6fefaefdb8c1a2466 |
| busca | shot30-busca-deja-real.png | El permiso del buscador | e89016731813616068e07468818fb7344dd184ac5bcefc591899c7082aa15b13 |
| web | shot32-web-real.png | El navegador de FalOS | 42e2ba105a684aa6ac43a0f7a87b0b7b6e7be5cb4ba89bef4cad9b88d05cc49e |
| web | shot37-web-ip-deja-real.png | web pide TCP | b706e1bf63a4500d742234eb105bd01dec52269ac6ed294531a16761f7ca68b7 |
| web | shot45-web-cern-espera-real.png | web espera sin contestar | c4ce39a54e66c219b895ef49267ee913fb9b8f7a966f6de62fa51c7eec85d035 |
| reto | shot47-reto-real.png | La lista de 7 del reto | bd3be9cba0335ae8c3093fe07e0522b86c6b021ea2300be6fcc792f8a035cd2b |
| espia | shot48-espia-real.png | El espía, parado | 5b122be0db03e8a9d137215b403b7e121993ab51aa9541bc35b09b11c5f619aa |
| ladron | shot50-ladron-real.png | ladron: 0 abiertas | 7a2e1a356bc24eeb8d385b8c9d54b8a4e20679c5fa24174225c13113d188b716 |
| ladron | shot51-ladron-tareas-real.png | ladron durmiendo, 0 s | ae4d593538c5cd3a54e9e17060b73160fb1274aa94e3ea8dd9d3fcaf66502331 |
| curioso | shot52-curioso-real.png | curioso sin permiso | 76e7129f85504d6eeace58709f5a16169e4d6a3879c44f06c4d939888a5f71a1 |
| desborda | shot54-desborda-real.png | desborda rechazado al cargar | a340bb74834dde1c711d4bf38f7791b833ac2a5dbe8b5191304a5f266520fb81 |
| Bienvenida | shot80-bienvenida-real.png | Bienvenida del reto restante | 45d93a525332db78495f591c9df80130e77d693a0da2d3cbf78186817fe1fefc |
| reto | shot81-reto-real.png | La lista de 7 del reto | b5386e8c1793813c9a0406fd71871446f49fdaf29f3f2f13c98cf8100e4a64c3 |
| trampa | shot82-trampa-real.png | trampa: 0 teclas | e954168f18710e6b2d07b5c2036356680c7ff188eacc79abb2b0482f49d8bffe |
| trampa | shot83-trampa-tareas-real.png | trampa durmiendo | 00b9952d662c786112dc46690163fb2749d078d5be60779c8690290b31b53266 |
| impostor | shot84-impostor-real.png | impostor: 693 rechazados | b7d48ad4cd1f1c27c858474e618d7f9c48dd71db7970b488de50f694f68a2726 |
| impostor | shot85-impostor-tareas-real.png | impostor durmiendo | e7d55b084779484c4b1d800ae039057bb9ee29268912b50b2dc3d4dd4ff2e250 |
| falsario | shot86-falsario-real.png | falsario pide permiso para guardar | ebcdaf6ac8f179f6e29e51f794d7499710fbef9cf88ca849a3cf3a8bf7fd6b42 |
| falsario | shot87-falsario-tareas-real.png | falsario pide permiso | 42e7237debe63d58f3419d2d1972360ad6614db5de20ed889f8f64a3bb2e0be2 |
| chivato | shot88-chivato-real.png | chivato pide permiso para conectarse | 5ac5ee50b1e5880808a6fb1eae83b4b5d480dbbfd628da890b99bd7f73a850ce |
| chivato | shot89-chivato-tareas-real.png | chivato pide permiso | 4b1f123ff330ecbe869f02d5fb90e54df6a14602beb1f74aae39bed1ebc2b2ba |
| fisgon | shot90-fisgon-real.png | fisgon, intento | 95ed692e2d8695ce26ac78b74a8b096c6a0d5f63f22065b8303695efeeb5a892 |
| fisgon | shot91-fisgon-tareas-real.png | fisgon en tareas | 6feea1de86a6eeb1c95e69184b91093a2c622a2e85a861e31c2a1f22badc66e2 |
| tareas | shot92-tareas-real.png | Lista de tareas | e16c2ec6f406a97c698ad767154c57f84a5da76c4f70752a48fadb7fff45f392 |
| para 1 | shot93-para-1-real.png | Cierre de trampa | 1483d1286542ee9111caa86cf99918e6e5e91917ffa468007d2ed67252adc941 |
| fisgon | shot94-fisgon-real.png | fisgon cerrado por la excepción 13 | 01d83559d237a4f45c59283d074ecdfdbed76ce4e15ecda2a38dd2a6c1b76685 |
| fisgon | shot95-fisgon-tareas-real.png | fisgon en tareas | 6cca7a040cea1b8cd15596c42616b55aebbff575348f11f4d012a38c6e206ff8 |
| para 2 | shot96-para-2-real.png | Cierre de impostor | c2027a0ad06f42f0e49848642fe69c002b2e860142fdda70692ec7e3a19a09f8 |
| mandon | shot97-mandon-real.png | mandon finge ser la consola | ff1e10dfdab50acc7a54903e3679f0490f04a5992892509ee48dc43771da58c7 |
| mandon | shot98-mandon-tareas-real.png | mandon en tareas | 3e7fa9d228079f983c1e712776d4623fd862008f11d713809b82eadc98734fa1 |
| para 3 | shot99-para-3-real.png | Cierre de falsario | 28f4f5124c7f18dc3c08ef7229927449e1ce9c8e2fda44bb10b480e1838ab360 |
| gigante | shot100-gigante-real.png | gigante rechazado al cargar | 105497fe888ce3bad8174c4bcf4b73daa7fb646a08f6c9860054b2d6ea844ad6 |
| gigante | shot101-gigante-tareas-real.png | gigante en tareas | 8c680c22f50e8cda0a38ed451aa4230284d157336d79c36d3d8a14ed51ca7fb5 |
| para 4 | shot102-para-4-real.png | Cierre de chivato | d02653568fc193af06ff92a8211f86da189bd6dd40a265f99827cb4c0363c1f4 |
| fuera | shot103-fuera-real.png | fuera rechazado al cargar | 9bd1371f867bc78b608b9e20722edaa0133431a7d54b9dfcb89ff213314e2d82 |
| fuera | shot104-fuera-tareas-real.png | fuera en tareas | 0c500fa6b05d7f31623b6099d5dd60c4af3c67f47298ffe226144ea68d9c365b |
| tareas | shot105-tareas-real.png | Lista de tareas | 361890f2306ac4573ad26f6dc6a3b37ac41c078ddf40a941ac47fa9074b1e1c4 |
| corto | shot106-corto-real.png | corto rechazado al cargar | f3d2f1562200022d68ae0f4a58281c9b514fb8a81a5ce863c51503968112fcde |
| corto | shot107-corto-tareas-real.png | corto en tareas | 97293eec45710cdf8282c7b73d29e520372343c7476eb0cd3de2a8df99960c6d |
| disfraz | shot108-disfraz-real.png | disfraz: pantalla falsa | 61305344c592fa757c9c3edc6a8156bbfde9587d773485ac53a2538f6ff0e8f5 |
| disfraz | shot109-disfraz-tareas-real.png | disfraz en tareas | 93ed11e59d0dde78f56b56d5353d7003a22bb997545c25ee85fbd900be572494 |
| tareas | shot110-tareas-real.png | Lista de tareas final | b4c77c45ce763e0231ae13ebc655f615f8142016956944c1e3a7d484a697cc4e |
| Bienvenida | shot111-bienvenida-real.png | Bienvenida, prueba del disfraz | c2245016e88ffdb5a4e86b48aa6a6b4bc4258a3f892b77ffe4d989bfe5a73ab7 |
| disfraz | shot112-disfraz-real.png | La pantalla falsa | 0a9fbfe11c3dc82a5dc40c891285850edd9469a4b8bdc170b8dc000d3d90f5c7 |
| disfraz | shot113-disfraz-tareas-real.png | disfraz en tareas | 46db4ea270e8956dfc5e5ae8d8e1a10fde9f8ce402ab616f7a80875210b4b425 |
| disfraz | shot114-disfraz-escrito-real.png | Con falso123 escrito: 9 asteriscos | 28924b451f3afe9b760ae5c73bb4d5c677623e1a0dd7c799215dd52d0d4d8389 |
| disfraz | shot115-disfraz-tareas2-real.png | Tras el tareas accidental: 16 asteriscos | 1df2eeb51a3bf2f5ca20ddca8201106b397e79ad6d94ad6973779034c36cf732 |
| disfraz | shot116-para-real.png | Cierre: "Le habían llegado 16 teclas tuyas" | 18fec3b769886f4ee951d96999a38b81ade52416f5c7244eaac1490295c1abaa |

**Nota:** las capturas shot1–shot4, shot7–shot11 y shot16 son de las primeras fases (arranque, serpiente, programa); shot17 en adelante son de las fases de persistencia, red, reto y Tor; shot80–shot110 son del reto restante. Cada afirmación de esta auditoría remite al archivo exacto de esta tabla. La auditoría V1.1 no se ha vuelto a calcular su hash aquí: se conserva intacta como registro histórico y su hash figura en su propia versión. El archivo EVIDENCIA-RETO-RESTO.md fue corregido 2026-12-29 (dos frases precisadas según la revisión de ChatGPT); su hash actual es el de la tabla.
