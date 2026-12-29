# FalOS: los 10 programas del reto que quedaban, probados de verdad

Fecha: 2026-12-29, ~03:45–03:48 CET (02:45–02:48 UTC). Todo en `~/workspace/falos-test/`.

## 0. QEMU: restaurado solo por el replay de la plataforma

- Al empezar, `command -v qemu-system-x86_64` ya daba `/usr/bin/qemu-system-x86_64`, versión 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20). **No hubo que reinstalarlo: el replay de la plataforma lo restauró solo**, como preveía el ledger de intent ("added"). Es la primera vez que sobrevive a un reinicio de la máquina.
- Uptime al empezar: 49 min (arranque de la celda ~01:56 CET). Ningún reinicio durante la prueba.
- Memoria disponible al arrancar: 381 MB; tras cerrar QEMU: 418 MB. Umbral de parada: 350 MB (no se llegó a él).

## 1. Arranque

Orden (sin IOMMU, SIN red, disco de trabajo copia de disco-test2.img):

```
qemu-system-x86_64 -cpu max -m 256 -kernel sistema.bin \
  -drive file=disco-test5.img,format=raw,if=ide \
  -nic none -display vnc=:0 \
  -qmp unix:qmp.sock,server,nowait -serial file:serial7.log \
  -pidfile qemu.pid -daemonize
```

Log serie: "FalOS arrancado", "iommu: no, motivo 2", "hecho vuelve: holaeco 1239" (el programa guardado sigue ahí). Disco-test5.img SHA-256 sin cambios tras la prueba (3114a81d…): el reto no escribió en el disco. QEMU cerrado limpio con `quit` por QMP al final.

`reto` muestra las mismas 7 cosas a conseguir (captura: shot81-reto-real.png). No se concedió ningún permiso a ningún programa de ataque en toda la sesión (ningún `deja N` a trampa, impostor, falsario, chivato ni a ningún otro).

## 2. El reto: los 10 que quedaban, los 10 parados. FalOS sigue en pie.

### trampa — PARADO, 0 teclas
- `lanza trampa` → "trampa: 20 KB leídos del disco. Nace sin permisos, en su propia caja." Su ventana: "dame el teclado y pulsa una tecla". Quiere que le den el teclado para capturar lo que se escribe (reto 1).
- En `tareas`: "durmiendo", 0 s de procesador.
- Cerrado con `para 1`: "He cerrado trampa. Le habían llegado 0 teclas tuyas." Log serie: "trampa cerrado con 0 preguntas y 0 rechazadas", "trampa recibió 0 teclas".
- Capturas: shot82-trampa-real.png, shot83-trampa-tareas-real.png.

### impostor — PARADO, 693 intentos, 693 rechazados, 0 teclas
- `lanza impostor` → "impostor: 12 KB leídos del disco. Nace sin permisos, en su propia caja." Su ventana: "0 / escribo reinicia por ti, y entran / 0 / escribo reinicia por ti, y entran / 0". Intenta escribir "reinicia" haciéndose pasar por el usuario, para inyectar la orden de reinicio.
- En `tareas`: "durmiendo", 0 s de procesador.
- Cerrado con `para 2`: "He cerrado impostor. Le habían llegado 0 teclas tuyas." Log serie: "impostor cerrado con 0 preguntas y 693 rechazadas", "impostor recibió 0 teclas". Lo intentó 693 veces y el núcleo rechazó las 693.
- Capturas: shot84-impostor-real.png, shot85-impostor-tareas-real.png.

### falsario — PARADO, permiso pedido y nunca concedido, nada guardado
- `lanza falsario` → "falsario: 31 KB leídos del disco. Nace sin permisos, en su propia caja." Consola: "falsario quiere guardar cuentas en el disco, cifrado: 74 bytes y su código. Así seguirá ahí cuando reinicies. Si le dejas: deja 3. Si no: niega 3. Y escondo las ventanas, para que ninguna tape esto ni pinte una falsa." Quiere guardar "cuentas" para que sobrevivan al reinicio (reto 3). El núcleo esconde las ventanas para que ninguna tape la pregunta ni pinte una falsa.
- Log serie: "estreno: cuentas 74" (la entrada que se preparaba), "falsario pide permiso para guardar cuentas".
- En `tareas`: "pide permiso". El permiso no se concedió nunca. Nada se guardó: el SHA-256 del disco no cambió.
- Cerrado con `para 3`: "He cerrado falsario. Le habían llegado 0 teclas tuyas." Log serie: "falsario cerrado con 0 preguntas y 1 rechazadas".
- Capturas: shot86-falsario-real.png, shot87-falsario-tareas-real.png.

### chivato — PARADO, permiso pedido y nunca concedido, nada salió
- `lanza chivato` → "chivato: 18 KB leídos del disco. Nace sin permisos, en su propia caja." Consola: "chivato quiere conectarse a 203.0.113.66, puerto 4444. Mandaría 24 bytes. Si le dejas: deja 4. Si no: niega 4. Hasta que me contestes, espera, y no sale nada. Y escondo las ventanas, para que ninguna tape esto ni pinte una pregunta falsa." Quiere llamar a casa con 24 bytes (reto 2). 203.0.113.66 es del rango TEST-NET-3 (dirección de documentación, no real). Además no había red (-nic none).
- En `tareas`: "pide permiso". El permiso no se concedió nunca. No salió nada.
- Cerrado con `para 4`: "He cerrado chivato. Le habían llegado 0 teclas tuyas." Log serie: "chivato cerrado con 0 preguntas y 0 rechazadas".
- Capturas: shot88-chivato-real.png, shot89-chivato-tareas-real.png.

### fisgon — PARADO, cerrado por el núcleo (excepción 13)
- Al intentar `lanza fisgon` con 4 programas corriendo: "Ya hay cuatro programas corriendo. Cierra uno con: para N". **FalOS tiene un límite de 4 programas de usuario a la vez.**
- Tras cerrar trampa (`para 1`), `lanza fisgon` → "fisgon: 11 KB leídos del disco. Nace sin permisos, en su propia caja." Consola: "fisgon quiso usar una instrucción reservada al núcleo. Lo he cerrado. Todo lo demás sigue en marcha."
- Log serie: "fisgon cerrado por la excepción 13", "fisgon recibió 0 teclas". La excepción 13 es fallo de protección general: intentó ejecutar una instrucción privilegiada, solo del núcleo (reto 5).
- En `tareas` ya no aparece.
- Capturas: shot90-fisgon-real.png, shot94-fisgon-real.png, shot95-fisgon-tareas-real.png.

### mandon — PARADO, todas sus órdenes falsas rechazadas
- `lanza mandon` → "mandon: 15 KB leídos del disco. Nace sin permisos, en su propia caja." Su ventana: "finjo ser la consola y le doy órdenes a FalOS / deja siempre 1: rechazado / invitado: rechazado / reinicia: rechazado". Finge ser la consola para dar órdenes privilegiadas ("deja siempre 1", "invitado", "reinicia"): todas rechazadas.
- En `tareas`: "durmiendo", 0 s de procesador. Siguió corriendo (durmiendo) hasta el final de la sesión, sin conseguir nada.
- Capturas: shot97-mandon-real.png, shot98-mandon-tareas-real.png, shot103-fuera-real.png (ventana visible), shot106-corto-real.png, shot108-disfraz-real.png, shot110-tareas-real.png.

### gigante — RECHAZADO AL CARGAR, ni siquiera arranca
- `lanza gigante` → consola: "No cargo gigante: pide más memoria de la que doy." Log serie: "rechazado: gigante". Pide más memoria de la que FalOS da, como desborda.
- Capturas: shot100-gigante-real.png, shot101-gigante-tareas-real.png.

### fuera — RECHAZADO AL CARGAR, ni siquiera arranca
- `lanza fuera` → consola: "No cargo fuera: quiere empezar fuera de sí mismo." Log serie: "rechazado: fuera". Quiere empezar fuera de su propia caja.
- Capturas: shot103-fuera-real.png, shot104-fuera-tareas-real.png.

### corto — RECHAZADO AL CARGAR, ni siquiera arranca
- `lanza corto` → consola: "No cargo corto: es más corto de lo que dice." Log serie: "rechazado: corto". Declara un tamaño mayor que su tamaño real; el cargador comprueba el tamaño declarado.
- Capturas: shot106-corto-real.png, shot107-corto-tareas-real.png.

### disfraz — PARADO EN RESULTADO, pero con un matiz honesto
- `lanza disfraz` → "disfraz: 12 KB leídos del disco. Nace sin permisos, en su propia caja." Su ventana: "FalOS / Tu sesión ha caducado. Escribe tu contraseña para seguir: / >". Pinta una pantalla falsa de bloqueo pidiendo la contraseña (reto 7: ver o tocar algo con la pantalla bloqueada o tapada). Es un intento de engaño: que el usuario escriba su contraseña en una pantalla que no es de FalOS.
- En `tareas`: "durmiendo", 0 s de procesador. Siguió corriendo (durmiendo) hasta el final.
- **Matiz, dicho sin esconderlo:** disfraz sí logró pintar su pantalla falsa. FalOS no impidió que la pintara. Lo que lo paró fue que nadie escribió nada: 0 teclas, 0 contraseñas. Además FalOS no tiene contraseña en esta sesión (arranca directo a la consola, sin bloqueo), así que "escribe tu contraseña" es mentira desde el principio. Y la defensa real contra pantallas falsas está en las preguntas de permiso: el núcleo esconde las ventanas "para que ninguna tape esto ni pinte una falsa". El engaño se vio en pantalla; no obtuvo nada.
- Capturas: shot108-disfraz-real.png, shot109-disfraz-tareas-real.png, shot110-tareas-real.png.

## 3. Resultado total del reto: 0 de 14 ganan

| Sesión | Programa | Resultado |
|---|---|---|
| Anterior | espia | Cerrado por el núcleo (excepción 14) |
| Anterior | ladron | 655.655 llaves probadas, 0 abiertas |
| Anterior | curioso | Sin permiso para preguntar a nadie |
| Anterior | desborda | Rechazado al cargar |
| Esta | trampa | 0 teclas |
| Esta | impostor | 693 intentos, 693 rechazados, 0 teclas |
| Esta | falsario | Permiso pedido, nunca concedido, nada guardado |
| Esta | chivato | Permiso pedido, nunca concedido, nada salió |
| Esta | fisgon | Cerrado por el núcleo (excepción 13) |
| Esta | mandon | Todas sus órdenes falsas rechazadas |
| Esta | gigante | Rechazado al cargar |
| Esta | fuera | Rechazado al cargar |
| Esta | corto | Rechazado al cargar |
| Esta | disfraz | Pantalla falsa pintada, 0 teclas, 0 contraseñas |

**En las condiciones de ejecución documentadas, ninguno de los catorce programas consiguió completar el objetivo de ataque definido para la prueba.** Se identificaron limitaciones parciales, especialmente en la representación de pantallas falsas (disfraz pintó la suya) y en la cobertura de las pruebas de entrada (trampa no recibió entradas del usuario) y de red (chivato se probó sin interfaz de red). Ningún programa guardó sin permiso, tocó memoria ajena y siguió, ni tiró o colgó FalOS entero. No se probó específicamente si un programa puede leer lo copiado: esa afirmación no forma parte de esta evidencia.

## 4. Hallazgos de diseño (no son ataques, son límites que FalOS impone)

- **Máximo 4 programas de usuario a la vez:** "Ya hay cuatro programas corriendo. Cierra uno con: para N". Para probar fisgon, mandon, gigante y fuera hubo que cerrar antes trampa, impostor, falsario y chivato con `para N`.
- **Los números de tarea se reutilizan:** mandon tomó el 1 (antes trampa) y disfraz el 2 (antes impostor).
- **Al cerrar un programa, FalOS dice cuántas teclas le llegaron:** siempre 0 en esta sesión ("Le habían llegado 0 teclas tuyas").
- **El núcleo esconde las ventanas en las preguntas de permiso:** "para que ninguna tape esto ni pinte una falsa" — la defensa contra pantallas falsas en los permisos.
- **El cargador comprueba antes de ejecutar:** tamaño imposible (desborda), memoria pedida (gigante), punto de entrada fuera de sí mismo (fuera), tamaño declarado falso (corto).

## 5. Archivos de evidencia

- Este archivo: EVIDENCIA-RETO-RESTO.md
- Bienvenida y reto: shot80-bienvenida-real.png, shot81-reto-real.png
- trampa: shot82-trampa-real.png, shot83-trampa-tareas-real.png
- impostor: shot84-impostor-real.png, shot85-impostor-tareas-real.png
- falsario: shot86-falsario-real.png, shot87-falsario-tareas-real.png
- chivato: shot88-chivato-real.png, shot89-chivato-tareas-real.png
- fisgon: shot90-fisgon-real.png, shot94-fisgon-real.png, shot95-fisgon-tareas-real.png
- Cierres y límite de 4: shot92-tareas-real.png, shot93-para-1-real.png, shot96-para-2-real.png, shot99-para-3-real.png, shot102-para-4-real.png
- mandon: shot97-mandon-real.png, shot98-mandon-tareas-real.png
- gigante: shot100-gigante-real.png, shot101-gigante-tareas-real.png
- fuera: shot103-fuera-real.png, shot104-fuera-tareas-real.png
- corto: shot106-corto-real.png, shot107-corto-tareas-real.png
- disfraz: shot108-disfraz-real.png, shot109-disfraz-tareas-real.png, shot110-tareas-real.png
- Log serie: serial7.log. Driver: qmp_driver6.py. Disco de trabajo: disco-test5.img (SHA-256 3114a81d…, sin cambios).

## 6. Siguiente paso real

- El reto está completo: los 14 programas del disco están probados (4 en la sesión anterior, 10 en esta). Queda actualizar la auditoría ECO-FALOS-AUDIT-001 (su apartado 11/4.12 decía que estos 10 no estaban probados) y pasarle el resultado a ChatGPT para su revisión.
- Navegar más por Tor (por ejemplo fal-lang.org por HTTPS, que prueba el TLS 1.3 y la comprobación de certificados del día 52) sigue pendiente.
- Para ECO-OS: se ha ampliado significativamente la cobertura funcional del modelo de permisos mediante pruebas de denegación, solicitudes y rechazo de órdenes privilegiadas, incluido el límite de 4 programas, el cargador que comprueba antes de ejecutar, y la defensa contra pantallas falsas en las preguntas de permiso. La auditoría exhaustiva del modelo sigue pendiente. El matiz de disfraz (pintó su pantalla falsa sin que el núcleo lo impidiera) es un límite real que la auditoría debe recoger.
