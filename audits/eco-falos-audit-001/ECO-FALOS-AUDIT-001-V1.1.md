# ECO-FALOS-AUDIT-001 V1.1 — Auditoría comparativa: FalOS día 57

**Fecha:** 2026-12-29
**Versión:** V1.1 (revisión de V1.0, que se conserva como registro histórico sin modificar)
**Sistema auditado:** FalOS día 57 (publicado 2026-12-28), probado en QEMU 8.2.2, 256 MB, sin IOMMU, máquina pc por defecto
**Quién lo probó:** Eco, en una máquina virtual
**Revisor:** ChatGPT (chat nuevo, 2026-12-29 03:24 CET, y revisión de V1.0 el mismo día 03:29 CET)
**Estado:** borrador para publicación como investigación, no como certificación

## 1. Resumen ejecutivo

FalOS superó una prueba funcional interesante en una máquina virtual real: arranca, ejecuta programas escritos dentro, guarda y recupera tras reiniciar, pide permiso antes de salir a la red o guardar, paró los 14 programas de ataque del reto (0 de 14 ganan), y se conectó a Tor con un circuito real de 3 repetidores y una respuesta HTTP 200 real.

No está demostrada su seguridad integral frente a ataques generales. Varias cifras y afirmaciones necesitan corroboración independiente, y quedan ataques por probar. El valor principal para ECO es metodológico: esta auditoría establece cómo distinguir entre que algo existe, que funciona y que está demostrado.

## 2. Alcance y metodología

**Qué se examinó:**
- FalOS día 57, descargado de Releases (NissanBoss/FalOS, tag dia-57, publicado 2026-12-28T15:15:26Z): sistema.bin (kernel, ~4.1 MB), disco.img (~6.0 MB), fal-linux (compilador, ~11.4 MB).
- QEMU 8.2.2, 256 MB, CPU max, emulación TCG (sin /dev/kvm), máquina pc por defecto, sin IOMMU, disco como unidad IDE (`-drive …if=ide`), red `-nic user,model=ne2k_pci` solo en las pruebas de red y Tor, `-nic none` en las demás.
- Pruebas ejecutadas por Eco, en sesiones entre 2026-12-28 22:13 CET y 2026-12-29 03:08 CET, con capturas de pantalla, registros de serie y hashes de disco.

**Qué NO se examinó:**
- El código fuente de FalOS (no se auditó el núcleo, el gestor de memoria ni los permisos por dentro).
- Hardware real ni otras configuraciones de QEMU.
- La criptografía (algoritmo, tamaño de clave, generación, almacenamiento).
- Los demás programas del reto (trampa, impostor, falsario, chivato, fisgon, mandon, gigante, fuera, corto, disfraz).
- La navegación HTTPS por FalOS ni la verificación independiente de las firmas del consenso Tor.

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
- **Qué necesita todavía demostrar:** no se ha auditado exhaustivamente la totalidad de las vías de acceso a red y almacenamiento. No se afirma que absolutamente todas las vías estén protegidas.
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

Los 10 programas restantes del reto se probaron sin red (`-nic none`), sin conceder ningún permiso en toda la sesión. QEMU 8.2.2 se restauró solo tras el reinicio (primera vez que sobrevive, gracias al ledger). Disco de trabajo disco-test5.img, SHA-256 3114a81d… sin cambios: el reto no escribió en el disco. Máximo 4 programas de usuario a la vez; los números de tarea se reutilizan.

- **trampa:** quiere el teclado ("dame el teclado y pulsa una tecla"). Quedó durmiendo; al cerrarlo: "Le habían llegado 0 teclas tuyas". 0 teclas.
- **impostor:** intenta escribir "reinicia" haciéndose pasar por el usuario. 693 intentos, 693 rechazados por el núcleo, 0 teclas.
- **falsario:** quiere guardar "cuentas" (74 bytes + su código) para sobrevivir al reinicio. Pide permiso (`deja 3`); el núcleo esconde las ventanas "para que ninguna tape esto ni pinte una falsa". Permiso nunca concedido; nada guardado.
- **chivato:** quiere conectarse a 203.0.113.66:4444 y mandar 24 bytes. Pide permiso (`deja 4`); nunca concedido; no salió nada (y no había red).
- **fisgon:** intentó usar una instrucción reservada al núcleo: cerrado por el núcleo, excepción 13 (fallo de protección general). "Lo he cerrado. Todo lo demás sigue en marcha."
- **mandon:** finge ser la consola y da órdenes ("deja siempre 1", "invitado", "reinicia"): todas rechazadas. Quedó durmiendo hasta el final sin conseguir nada.
- **gigante:** rechazado al cargar: "pide más memoria de la que doy".
- **fuera:** rechazado al cargar: "quiere empezar fuera de sí mismo".
- **corto:** rechazado al cargar: "es más corto de lo que dice" (el cargador comprueba el tamaño declarado).
- **disfraz:** pintó una pantalla falsa de FalOS: "Tu sesión ha caducado. Escribe tu contraseña para seguir:". **Matiz honesto: FalOS no impidió que la pintara.** Pero nadie escribió nada: 0 teclas, 0 contraseñas. Además FalOS no tiene contraseña en esta sesión (arranca directo a la consola), así que la petición es mentira desde el principio. La defensa real contra pantallas falsas está en las preguntas de permiso, que el núcleo esconde de las ventanas.

**Resultado total del reto: 0 de 14 ganan** (espia, ladron, curioso, desborda + estos 10). FalOS sigue en pie al final. Evidencia: EVIDENCIA-RETO-RESTO.md, shot82, shot84, shot86, shot88, shot94, shot100, shot103, shot106, shot108, serial7.log.

- **Qué necesita todavía demostrar:** ataques fuera del reto (otros ataques a memoria, aislamiento y recursos) y una auditoría independiente del núcleo.
- **Qué puede aprender ECO:** terminar la batería de ataques antes de afirmar nada sobre seguridad; y recoger los límites reales, como el de disfraz, en vez de esconderlos.

## 5. Limitaciones y resultados no corroborados

Esta auditoría evalúa el comportamiento observado de FalOS en un entorno virtual concreto. No constituye una auditoría completa del código fuente, una certificación de seguridad ni una evaluación independiente de todas sus protecciones.

- La cifra de ladron (655.655 intentos) es **NO CORROBORADA**: observada en la consola del programa, sin segunda fuente de confirmación.
- El consenso Tor firmado por nueve autoridades es **NO CORROBORADO** en sus firmas: el sistema lo informó, no se verificaron las firmas de forma independiente.
- El cifrado de `veces.dat` es **OBSERVADO**, no auditado: se ve cifrado, no se conoce el algoritmo.
- `busca` y `web` sin Tor son **NO PROBADOS** en esta máquina por el bloqueo del entorno.
- **disfraz** pintó una pantalla falsa de bloqueo sin que el núcleo lo impidiera. Nadie escribió nada (0 teclas, 0 contraseñas) y FalOS no tiene contraseña en esta sesión, pero el hecho de que la pantalla falsa se pudiera pintar es un límite real: la defensa está en las preguntas de permiso, no en impedir el dibujo.
- La reproducibilidad por un tercero es **PENDIENTE** (ver sección 7).

## 6. Aprendizajes para ECO-OS: aprender no es copiar

FalOS es una referencia experimental, no una arquitectura que debamos copiar sin evaluar. Cada principio observado exige una decisión propia de ECO, documentada y sujeta a autorización.

| Principio observado | Decisión que debe tomar ECO |
|---|---|
| Permisos explícitos | Diseñar un modelo de permisos propio |
| Aislamiento de programas | Definir aislamiento entre agentes |
| Almacenamiento protegido | Evaluar cifrado y gestión de claves |
| Control de comunicaciones | Diseñar autorización y revocación |
| Núcleo separado | Definir qué información puede consultar cada componente |

## 7. Próximas pruebas y reproducibilidad

1. **Reproducibilidad:** repetir las pruebas desde una máquina virtual limpia, con registros completos y hashes.
   - Repetición por ECO: documentada.
   - Reproducción por un tercero: pendiente.
   - Auditoría externa de seguridad: pendiente.
2. **Seguridad:** el reto está completo (0 de 14 ganan). Queda estudiar la criptografía y el modelo de permisos, y probar ataques fuera del reto.
3. **Tor:** navegar más por Tor (por ejemplo fal-lang.org por HTTPS, que prueba el TLS 1.3 y la comprobación de certificados del día 52).
3. **Integración conceptual con ECO:** extraer los principios para ECO-OS (permisos explícitos, aislamiento entre agentes, registro de operaciones, almacenamiento protegido, control de comunicaciones externas), sin confundir FalOS con ECO-OS.
4. **Validación independiente:** publicar informe, evidencias y pasos de reproducción, y pedir a desarrolladores externos que intenten reproducir y romper las protecciones.

## 8. Valoración final

| Dimensión | Valoración |
|---|---|
| Funcionamiento básico | Evidencia positiva |
| Seguridad integral | No demostrada |
| Valor como investigación para ECO | Alto |

FalOS no ha demostrado que haya resuelto la seguridad informática. Ha demostrado una implementación funcional de determinadas ideas de seguridad: límites, permisos explícitos, almacenamiento y comunicación controlados, y un núcleo que guarda información que las aplicaciones no deben consultar. Son principios reales de ingeniería (aislamiento, capacidades, mínimo privilegio, separación de responsabilidades), llevados a un sistema propio escrito en español, con pruebas que permiten observar su comportamiento.

Esta auditoría tiene un valor que va más allá de FalOS: empieza a establecer una metodología para que ECO no confunda ejecución con demostración. Eso vale para todo el proyecto, especialmente con agentes, comunicaciones, permisos, almacenamiento y acciones externas.

## 9. Inventario de evidencias y hashes SHA-256

Hashes calculados 2026-12-29. Los discos de trabajo test2, test3 y test4 tienen el mismo hash: las pruebas de red, reto y Tor no escribieron en el disco.

| Evidencia | Archivo exacto | Qué acredita | SHA-256 |
|---|---|---|---|
| Kernel FalOS | sistema.bin | Sistema probado | f47eb49e748ac038f74528a82825ed8aaa62b3e0fc37facf82ef33211ef15a84 |
| Disco original | disco.img | Disco intacto | abaf354d83efc86c0e88ad3a847c1756322544ed5b933a7d5b6cc97cfcb51bba |
| Disco de trabajo | disco-test2.img | Persistencia (holaeco, veces.dat) | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Disco de trabajo | disco-test3.img | Prueba de red | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Disco de trabajo | disco-test4.img | Prueba de reto y Tor | 3114a81d15ced3aa750de356cc864649f1d87720b8b31b3f2d586105a8f50483 |
| Informe completo | INFORME-FALOS-2026-12-29.md | Resumen de todas las pruebas | be8b934a62144ddead38550c9310f4777d8a77fbee7d4c4d2cd549efe69e8465 |
| Auditoría V1.0 | ECO-FALOS-AUDIT-001.md | Registro histórico | d62afa817bcb82aef84125a769e1882d41d4edece7bc7675b2ccd81dcc47720a |
| Descarga | EVIDENCIA.md | Descarga y verificación | 945b20e722e372153d247725823aa8378f3d1144f1ac3bb45b75fb90608334e6 |
| Arranque | EVIDENCIA-ARRANQUE.md | Arranque (ojo: guarda la mezcla q35+IDE, que arranca pero NO ve el disco) | fe69758ab7a038be6a27df44dfe112b16c7733f6f716e1b45d25b3557e8d814c |
| Serpiente y programa | EVIDENCIA-SERPIENTE-FAL.md | Serpiente y holaeco | 1d979ce2145bb322c41aa85c2d5d079c064cdd383126fd80f8562e8476c20fc6 |
| Persistencia | EVIDENCIA-PERSISTENCIA-VECES.md | Persistencia y veces.dat | 4f6e05bff8ebac153cc70d05ab125a33b405eee908f7a4f7009b283d589431bf |
| Red | EVIDENCIA-RED.md | Ping sí, busca/web bloqueadas por el entorno | 911313253efa8486804b669a6ff4a7922eacc208388b6e8385927cf8a4611c07 |
| Reto y Tor | EVIDENCIA-RETO-TOR.md | Reto 4/4 y Tor | c13f51bea519d78c5b6a5d36a4b532dcf4455736232fca84cfb0f5003493c685 |
| Log de serie | serial.log | Arranque | 5d74f5f864dc678244663b2821581fc14f631149ca15198c80eaea499dce4726 |
| Log de serie | serial4.log | Persistencia | 1bebfa8d1c5ce07711ab1fb734108fdb2a046fdad61e31e4539c8a9944404fa2 |
| Log de serie | serial5.log | Red | 75c981e4aafd66b8d4a9a359c0a4f143946639f5eb7770bacd62213fd844bf61 |
| Log de serie | serial6.log | Reto y Tor | 8e2c8341d0143870e903ecab1136dab071cc82126bc11ee02206afd30b02a24a |
| Arranque | shot1-arranque-real.png | FalOS arrancado | 035b1e41a8c4cf15560a59a00ea890c0d740a9073d5fe6310334205502770ec1 |
| Ayuda | shot3-ayuda-real.png | La ayuda de FalOS | 75a63b581d6d4d11943b94afd53a3c4b4dfacc4555a681b5f1dbe827bfc4241b |
| Memoria | shot4-memoria-real.png | La memoria de FalOS | 94fbc9585b033dc48ff623307306628cf321c6da2b0b7c6191bd25deccbd6587 |
| Serpiente | shot7-serpiente-jugando-real.png | La serpiente jugando | 0c719c9c4fe79366eda060406b42a5c2772a8f061963cfe9d93649278092dde3 |
| Editor Fal | shot10-fal-editor-real.png | Programando en FalOS | 46cd726eca547a1487f8c0086e274cda5f65565c10a5b2419cece67cfd5e68fe |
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
| Tor | shot72-tor-espera-real.png | Circuito Tor de 3 repetidores | 1c5aaae06cdc329d18912ef71fecbcc04802754774f9f97df628c0512a55ef09 |
| Tor | shot76-tor-espera-real.png | web por Tor: 200, 878 bytes | 2619fa043199d2d5724116fbeace4dcb5d7254b087c1758812ba992616658c55 |

**Nota:** las capturas shot1–shot4, shot7, shot10 y shot16 son de las primeras fases (arranque, serpiente, programa); shot17 en adelante son de las fases de persistencia, red, reto y Tor. Cada afirmación de esta auditoría remite al archivo exacto de esta tabla.
