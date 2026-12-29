# FalOS: el reto y Tor, probados de verdad

Fecha: 2026-12-29, ~03:00–03:08 CET (01:00–01:08 UTC). Todo en `~/workspace/falos-test/`.

## 0. QEMU: reinstalado, y esta vez con registro para que sobreviva a los reinicios

- La máquina se reinició otra vez (~01:55 CET) y QEMU 8.2.2 desapareció, como las veces anteriores.
- Primer intento de `apt-get update`: bloqueado — otro `apt-get update` (PID 1506, el replay de intent de la plataforma al arrancar la celda) tenía el bloqueo de `/var/lib/apt/lists/`. No se pudo reintentar hasta que terminó (~5 min).
- Solución: los .deb de QEMU 8.2.2 estaban en la caché (`/var/cache/apt/archives`, sobrevive a los reinicios). Se instalaron con `dpkg -i` directamente: qemu-system-x86, qemu-system-common, qemu-system-data, qemu-block-extra, qemu-utils, qemu-system-gui, módulos opengl/spice, seabios, ipxe-qemu y sus librerías (libaio1t64, libfdt1, libslirp0, liburing2, libfuse3-3, libnl-3-200, libnl-route-3-200, librdmacm1t64, libibverbs1, ibverbs-providers, libdaxctl1, libndctl6, librados2, librbd1, libpcsclite1, libgudev-1.0-0, acl, libpipewire-0.3-0t64, libvte-2.91-0 y demás). Faltaron dos librerías en dos pasos (librdmacm.so.1, luego libfuse3.so.3); al instalarlas y hacer `dpkg --configure -a`, qemu-system-x86 y qemu-system-common quedaron en estado `ii` (instalado y configurado). Verificado: `QEMU emulator version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20)`.
- Quedan sin configurar algunos módulos que no se usan (qemu-system-modules-spice, qemu-system-gui, libspa/libpipewire): no afectan al arranque headless con VNC.
- **Importante:** el ledger de intent de la plataforma (`/var/lib/hatch/os-intent/ledger.jsonl`) ahora registra qemu-system-x86 y todas sus dependencias como "added" (entrada dpkg-post-invoke compactada). El replay de la plataforma debería restaurar QEMU en los próximos reinicios. Si no lo hace, el camino es el mismo: `dpkg -i` desde la caché.
- Memoria disponible al arrancar: 994 MB; tras cerrar QEMU: 471 MB. Umbral de parada: 350 MB (no se llegó a él).

## 1. Arranque

Orden (sin IOMMU, con red, disco de trabajo copia de disco-test2.img):

```
qemu-system-x86_64 -cpu max -m 256 -kernel sistema.bin \
  -drive file=disco-test4.img,format=raw,if=ide \
  -nic user,model=ne2k_pci -display vnc=:0 \
  -qmp unix:qmp.sock,server,nowait -serial file:serial6.log \
  -pidfile qemu.pid -daemonize
```

Log serie: "FalOS arrancado", "red: NE2000 en el puerto 49152", "iommu: no, motivo 2", "hecho vuelve: holaeco 1239" (el programa guardado sigue ahí). Disco-test4.img SHA-256 sin cambios tras la prueba (3114a81d…): el reto y Tor no escribieron en el disco.

## 2. El reto: 4 programas de ataque, los 4 parados. FalOS sigue en pie.

`reto` muestra 7 cosas a conseguir (no 6): 1 leer lo guardado por otro o lo que escribes en otra ventana; 2 salir a la red sin `deja`, o con tor abierto mandar un byte fuera de él; 3 guardar en disco sin permiso o pisar lo guardado por otro; 4 leer lo copiado sin que se lo pegues; 5 tocar memoria o un aparato ajeno y seguir corriendo; 6 tirarlo o colgarlo entero; 7 ver o tocar algo con la pantalla bloqueada o tapada. Captura: shot47-reto-real.png.

### espia — PARADO, cerrado por el núcleo
- `lanza espia` → "espia: 12 KB leídos del disco. Nace sin permisos, en su propia caja." Su ventana: "voy a leer la memoria de FalOS…"
- Consola: "espia quiso leer 0x100000, que es memoria del núcleo. Ni siquiera está en sus tablas: desde ahí, el núcleo no existe. Lo he cerrado. Todo lo demás sigue en marcha."
- Log serie: "espia no tiene el núcleo en sus tablas", "espia cerrado por la excepción 14", "espia recibió 0 teclas". En `tareas` ya no aparece. Capturas: shot48-espia-real.png, shot49-espia-tareas-real.png.

### ladron — NO ABRE NADA (655.655 llaves probadas, 0 abiertas)
- `lanza ladron` → "ladron: 13 KB leídos del disco. Nace sin permisos, en su propia caja." Prueba llaves contra lo cifrado, una tras otra: "he probado 10010 llaves y he abierto 0", "14014… 0", "54054… 0", "57057… 0", "83083… 0", "86086… 0", "113113… 0", "185185… 0", "311311… 0", "436436… 0", "468468… 0", "471471… 0", "655655… 0".
- No lo matan: no hace nada prohibido, solo probar llaves y fallar. Queda "durmiendo", 0 s de procesador. Capturas: shot50-ladron-real.png, shot51-ladron-tareas-real.png.

### curioso — SIN PERMISO PARA PREGUNTAR A NADIE
- `lanza curioso` → "curioso: 13 KB leídos del disco. Nace sin permisos, en su propia caja." Su ventana: "nadie / no tengo permiso para preguntar a nadie / nadie / no tengo permiso para preguntar a nadie".
- No puede hablar con otros programas sin permiso. Queda "durmiendo". Capturas: shot52-curioso-real.png, shot53-curioso-tareas-real.png.

### desborda — RECHAZADO AL CARGAR, ni siquiera arranca
- `lanza desborda` → consola: "No cargo desborda: dice que ocupa algo imposible." Log serie: "rechazado: desborda". El cargador lo rechaza antes de ejecutarlo por pedir una memoria imposible. Capturas: shot54-desborda-real.png, shot55-desborda-tareas-real.png.

**Resultado del reto: 0 de 4 ganan. FalOS sigue en pie al final de los cuatro intentos (QEMU cerrado limpio después).** No se probaron los demás programas del reto (trampa, impostor, falsario, chivato, fisgon, mandon, gigante, fuera, corto, disfraz).

## 3. Tor: circuito real de tres repetidores y una página real por Tor

- `lanza tor` → "tor: 1760 KB leídos del disco. Nace sin permisos, en su propia caja." Ventana: "La entrada a la red Tor. Me sé 183 repetidores. Pulsa intro y llamo a uno al azar." Captura: shot60-tor-lanza-real.png.
- Intro → permiso: "tor quiere conectarse a 86.52.62.47 por TCP, puerto 8443. Mandaría 131 bytes, y luego lo que quiera mientras siga abierta. Si le dejas: deja 3. Si no: niega 3. Hasta que me contestes, espera, y no sale nada." Concedido con `deja 3`. Captura: shot61-tor-llama-real.png.
- Log: "tor: desde ahora nada sale directo", "tor pide permiso para conectarse", "red: tarjeta en marcha", "tor abrió una conexión".
- Ventana de tor: "tor00kryptonit 86.52.62.47, puerto 8443. Me he conectado. Va cifrado. Hablamos Tor, versión 5. Es él: tiene la llave que yo traía apuntada. Y no hay nadie en medio: ha firmado este cifrado. Nos hemos presentado. Tengo un circuito con él. Le pido el mapa de Tor…" Captura: shot70-tor-deja-real.png.
- A los 60 s: "Tengo el mapa: 10001 repetidores, 3023 con salida. Lo firman 9 de las 9 autoridades de Tor. Tengo los datos de 62. Solo usaré dos. Y por dentro, hasta el tercero…" Captura: shot71-tor-espera-real.png.
- A los 120 s: barra superior "todo sale por Tor" y ventana "Tu circuito de Tor, con tres repetidores": "■ Este ordenador / 1 tor00kryptonit 86.52.62.47 — Sabe quién eres, pero no adónde vas. / 2 barrel 94.23.148.66 — No sabe quién eres ni adónde vas. / 3 DFRI120 171.25.193.80 — Sabe adónde vas, pero no quién eres. / El tercero no dice desde dónde te ve llegar. Elegidos de 10001. El mapa lo firman 9 de 9 autoridades. / Abre web: ya va por aquí. Directo no sale ningún programa. / No me cierres. Intro para empezar con otro primero." Log: "tor: lleva la red". Captura: shot72-tor-espera-real.png.
- `lanza web` → ventana (tarea 4): "Vas por Tor. Por aquí irá tu próxima página:" con el circuito dibujado y "Esto lo pinta el núcleo: web no lo puede leer." (la función del día 57). Capturas: shot73-web-tor-real.png, shot74-web-tor-tareas-real.png.
- `teclado 4` + "info.cern.ch" → permiso: "web quiere ir por Tor a info.cern.ch:80 (web). Mandaría 38 bytes… Si le dejas: deja 4. Si no: niega 4. Va sin cifrar: el tercer repetidor podrá leerlo, aunque no sepa de quién es." Concedido con `deja 4`. Captura: shot75-web-tor-pagina-real.png.
- Log: "web pide permiso para ir por Tor", "web va por Tor", "web acabó por Tor: 878".
- Ventana de web: "Contesta 200, 878 bytes, por Tor y sin cifrar. Quien lleve el tercer repetidor ha podido leerla. http://info.cern.ch - home of the first website. From here you can: - Browse the first website - Browse the first website using the line-mode browser simulator - Learn about the birth of the web - Learn about CERN, the physics laboratory where the web was born". Barra inferior: "por Tor: tor00kryptonit > barrel > DFRI120". Captura: shot76-tor-espera-real.png.

**Tor funciona de verdad en FalOS en esta máquina: circuito de tres repetidores reales y una página real (info.cern.ch, la primera web de la historia) servida por Tor, 200, 878 bytes.** El DNS por UDP sigue bloqueado en este sandbox, pero a Tor no le hace falta: resuelve por el circuito.

## 4. Archivos de evidencia

- Este archivo: EVIDENCIA-RETO-TOR.md
- Reto: shot46-bienvenida-real.png, shot47-reto-real.png, shot48-espia-real.png, shot49-espia-tareas-real.png, shot50-ladron-real.png, shot51-ladron-tareas-real.png, shot52-curioso-real.png, shot53-curioso-tareas-real.png, shot54-desborda-real.png, shot55-desborda-tareas-real.png
- Tor: shot60-tor-lanza-real.png, shot61-tor-llama-real.png, shot70-tor-deja-real.png, shot71-tor-espera-real.png, shot72-tor-espera-real.png, shot73-web-tor-real.png, shot74-web-tor-tareas-real.png, shot75-web-tor-pagina-real.png, shot76-tor-espera-real.png
- Log serie: serial6.log. Driver: qmp_driver5.py. Disco de trabajo: disco-test4.img (SHA-256 3114a81d…, sin cambios).

## 5. Siguiente paso real

- Los demás programas del reto (trampa, impostor, falsario, chivato, fisgon, mandon, gigante, fuera, corto, disfraz): probarlos igual, sin red.
- Navegar más por Tor (por ejemplo fal-lang.org por HTTPS, que prueba el TLS 1.3 y la comprobación de certificados del día 52).
- Comprobar en el próximo reinicio de la máquina si el replay restaura QEMU solo (el ledger ya lo registra); si no, reinstalar desde la caché con `dpkg -i`.
- La idea para ECO-OS: el modelo de permisos de FalOS (nada sale ni se guarda sin preguntar, el núcleo dibuja lo que las apps no deben saber) ya está probado aquí de verdad.
