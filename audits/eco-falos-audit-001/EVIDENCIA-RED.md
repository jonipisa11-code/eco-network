# FalOS: red — ping, busca y web — PROBADO DE VERDAD (2026-12-29, 01:47–01:53 CET)

Carpeta: ~/workspace/falos-test/. QEMU 8.2.2 (seguía instalado). Memoria disponible antes de arrancar: 402 MiB (por encima del umbral de 350 MB); tras cerrar QEMU: 440 MiB. Sin cuelgues. Nada instalado, ningún archivo de ECO tocado. NO se probó Tor (siguiente paso, no este). Disco de trabajo: disco-test3.img, copia de disco-test2.img; SHA-256 antes y después: 3114a81d… (sin cambios: la prueba de red no escribió en el disco). disco.img original intacto: abaf354d…

Orden de arranque (sin IOMMU, con red de usuario):

```
qemu-system-x86_64 -cpu max -m 256 -kernel sistema.bin -drive file=disco-test3.img,format=raw,if=ide \
  -nic user,model=ne2k_pci -display vnc=:0 -qmp unix:qmp.sock,server,nowait \
  -serial file:serial5.log -pidfile qemu.pid -daemonize
```

Log serie: "red: NE2000 en el puerto 49152", "red: tarjeta en marcha", "FalOS arrancado". Driver: qmp_driver4.py (fases A–H2).

## 1. ping: SÍ funciona

- `ping` (orden de consola, sin argumentos) → "Ping a 10.0.2.2 desde 10.0.2.15. Sale porque lo has pedido tú. Su tarjeta es la 52:55:0a:00:02:02. Respuesta de 10.0.2.2: 32 bytes, en 20 ms" × 4. "4 enviados, 4 recibidos. Lo pediste tú. Un programa solo sale a la red si tú le dejas." Log serie: "ping: 10.0.2.2 contesta 4". Captura: shot27-ping-real.png.

## 2. busca: el permiso funciona; el DNS no contesta (culpa del entorno, no de FalOS)

- `busca` NO es una orden de consola: "No conozco la orden «busca». Escribe ayuda para ver las que sé." Es un programa: `lanza busca` → "busca: 29 KB leídos del disco. Nace sin permisos, en su propia caja."
- Permiso: "busca quiere preguntar al DNS de esta red, 10.0.2.3, puerto 53 (DNS). Mandaría 30 bytes. Si le dejas: deja 1. Si no: niega 1. Hasta que me contestes, espera, y no sale nada. Y escondo las ventanas, para que ninguna tape esto ni pinte una pregunta falsa." Tareas: "1 busca — pide permiso — 140 KB".
- `deja 1` → "busca puede hablar con el DNS de esta red hasta que se cierre. Con nadie más." (Barra: "busca habla con 10.0.2.3".) Su ventana: "pregunto al DNS por fal-lang.org" / "nadie contesta: -20". Log serie: "busca pide permiso para conectarse", "busca habló con la red: -20". Capturas: shot30-busca-programa-real.png, shot31-busca-tareas-real.png, shot30-busca-deja-real.png.
- **Causa verificada desde el anfitrión: el UDP está bloqueado en este sandbox.** Un programa en la máquina anfitriona intentando una consulta DNS por UDP a 8.8.8.8 y a 198.19.0.1 recibe "Operation not permitted" (EPERM). El DNS del invitado (UDP hacia 10.0.2.3, que reenvía al DNS del anfitrión) no puede funcionar nunca aquí. El DNS del anfitrión sí resuelve (fal-lang.org → 198.18.44.62; info.cern.ch → 198.18.44.64) porque usa su propio resolvedor, no UDP directo.

## 3. web: los permisos y el TCP funcionan; no llega ninguna página (culpa del entorno)

- `web` tampoco es una orden de consola: es un programa (`lanza web`, 1091 KB). Su ventana: "http://_ — Escribe una dirección, como info.cern.ch, y pulsa intro. No vas por Tor: sales directo a la web. ■ Este ordenador ■ La página te ve llegar desde tu dirección. Para ir por Tor: lanza tor". Tareas: "2 web — durmiendo — 1200 KB".
- Con "fal-lang.org" (tecleado sin guion por el matiz QMP de abajo, llegó como "fallang.org" la primera vez): web pide permiso DNS ("web quiere preguntar al DNS de esta red, 10.0.2.3, puerto 53 (DNS). Mandaría 29 bytes. Si le dejas: deja 2.") → `deja 2` → "web puede hablar con el DNS de esta red hasta que se cierre. Con nadie más." → "web habló con la red: -20" y "No contesta." (mismo fallo DNS que busca).
- Con la IP directa 198.18.44.62 (la de fal-lang.org según el DNS del anfitrión), web salta el DNS y pide TCP: "web quiere conectarse a 198.18.44.62 por TCP, puerto 80 (web). Mandaría 38 bytes, y luego lo que quiera mientras siga abierta. Si le dejas: deja 2." → `deja 2` → "web puede hablar con 198.18.44.62:80, y con el DNS, hasta que se cierre." (Barra: "web habla con 198.18.44.62".) Log serie: "web abrió una conexión", luego "web cerró la conexión: 0". Ventana: "Me conecto…" → "No contesta."
- Repetido con la IP de info.cern.ch (198.18.44.64, el ejemplo que el propio web sugiere): mismo resultado — "web abrió una conexión", "web cerró la conexión: 0", "No contesta."
- **Causa verificada desde el anfitrión:** el HTTPS funciona (curl a https://fal-lang.org/ → 200 en 1,0 s) y el HTTP con nombre también (http://info.cern.ch/ → 200, 646 bytes; http://example.com/ → 200, 577 bytes). Pero el HTTP a una IP directa devuelve vacío (curl a http://198.18.44.62/ → exit 52, respuesta vacía, con y sin cabecera Host). El DNS del sandbox devuelve IPs sintéticas del rango 198.18.44.x (proxy); el proxy espera peticiones con nombre (Host) y cierra las de IP directa sin responder. La petición de 38 bytes de web no recibe nada. En una máquina con internet normal (como la del autor, diario días 49–50: "llega la respuesta de GitHub", 685 bytes), esto funcionaría.
- **Conclusión: el invitado hace todo bien** (pide permiso, lo respeta, abre la conexión TCP); el entorno bloquea el UDP (DNS) y vacía el HTTP a IP directa. No es un fallo de FalOS.

## Matices del teclado por QMP (aprendidos en esta sesión)

- El guion "-" no llegaba como tal: la tecla QMP "slash" produce "-" en el teclado español de FalOS, y "shift-7" produce "/". La barra de direcciones no se borra sola: hay que borrar con retrocesos antes de escribir otra dirección (si no, el texto se añade). Las mayúsculas se siguen perdiendo por QMP sendkey (ya conocido). Un tecleo que va a la consola por error se ejecuta como orden ("No conozco la orden «http://198.18.44.64/»") — hay que dar `teclado N` antes de escribir en una ventana.

## Capturas (todas con su -real.png legible)

shot26-bienvenida, shot27-ping, shot28-busca (orden desconocida), shot29-busca-tareas, shot30-busca-programa, shot31-busca-tareas, shot30-busca-deja, shot32-web, shot33-web-tareas, shot34-web-pagina, shot35-web-deja, shot36-web-ip (dirección mal formada), shot38-web-borrada, shot39-web-ip2, shot41-web-cern, shot42-web-cern-deja, shot43-web-borrada2, shot44-web-cern2, shot45-web-cern-espera. Log serie: serial5.log. Driver: qmp_driver4.py.

## Cierre

QEMU cerrado limpio con `quit` por QMP. Nada instalado, ningún archivo de ECO tocado, sin Tor. Nada inventado.

## Siguiente paso real

- El `reto` (los programas ya están en el disco: espia, ladron, trampa, impostor, falsario, curioso, chivato, fisgon, mandon, desborda, gigante, fuera, corto, disfraz) — no necesita red, se puede probar aquí.
- Tor dentro de FalOS (`tor.prg` está en el disco): necesita TCP, no UDP para el consenso inicial (descarga por TCP a direcciones fijas), así que podría funcionar pese al bloqueo de DNS. Es el paso más avanzado.
