# FalOS arrancado de verdad en QEMU — evidencia

Fecha: 2026-12-28, 21:23 UTC (22:23 CET). Carpeta: ~/workspace/falos-test/
Estado previo: QEMU 8.2.2 ya instalado; archivos verificados (sistema.bin f47eb49e…, disco.img abaf354d…).

## Orden exacta usada

Fuente: README de https://github.com/NissanBoss/FalOS
- Base (README): `qemu-system-x86_64 -machine q35 -device intel-iommu -device edu -kernel sistema.bin`
- Disco (README, sección de red): `-drive file=disco.img,format=raw,if=ide`
- Adaptada a esta prueba: 256 MB, sin red, sin pantalla física (VNC), control por QMP.

```
qemu-system-x86_64 -machine q35 -device intel-iommu -device edu -cpu max -m 256 \
  -kernel sistema.bin -drive file=disco-test.img,format=raw,if=ide \
  -nic none -display vnc=:0 -qmp unix:qmp.sock,server,nowait \
  -serial file:serial.log -pidfile qemu.pid -daemonize
```

Notas:
- Se usó una copia del disco (`disco-test.img`); el `disco.img` original verificado quedó intacto.
- Sin /dev/kvm en esta máquina: emulación TCG (sin aceleración por hardware).
- Memoria disponible antes de arrancar: 609 MB (umbral de parada: 400 MB). Después: 548 MB.
- FalOS NO escribe por el puerto serie (lo dice el README), así que la pantalla se capturó con `screendump` de QMP; el teclado se envió con `sendkey` de QMP (driver: `qmp_driver.py`).
- Aviso de QEMU al arrancar: `multiboot knows VBE. we don't` — no impidió nada; el modo gráfico 960x600 funcionó.

## Resultado: SÍ arrancó

Log del puerto serie (`serial.log`):
```
apagar: puerto 1540
apagar: valor 8192
FalOS arrancado
usb: 0
iommu: encendido, todo el DMA bloqueado salvo 0 trozos de la BIOS
ratón listo
azar: del procesador
iommu: ningún aparato puede fingir interrupciones
pantalla lista
```

## Lo que mostró la pantalla (4 capturas, 960x600)

Barra superior en todas: `FalOS`, `21:23 UTC`, `día 57`.

### shot1-arranque.png — pantalla de bienvenida
Arrancó directo a la consola, sin pantalla de bloqueo ni contraseña.
"Hola. Soy FalOS, un sistema operativo escrito en Fal, un lenguaje de programación en español."
"La letra y el cernícalo los pinta, píxel a píxel, un programa que no tiene permisos."
"Aquí ningún programa guarda, sale a la red ni ve tus teclas si tú no le dejas. Y si alguno intenta algo más, lo cierro."
"Cada programa sale en su ventana, y el borde lo pinto yo, del color de su caja. Él no puede tocarlo."
"Prueba lanza serpiente, que es un juego, lanza notas, que las guarda cifradas, o lanza fal, para programar en Fal sin salir de aquí. Escribe ayuda para ver lo que sé hacer, o reto si quieres romperme."
Cernícalo con gorro de Papá Noel junto a un portátil. Prompt `>` listo.

### shot2-tras-intro.png — Intro funciona
El Intro pulsado por QMP añadió una segunda línea de prompt vacía. El teclado llega a FalOS.

### shot3-ayuda.png — `ayuda` funciona
La salida de `ayuda` (final visible): órdenes `usb`, `pendrive` (sella, copia, al quitarlo bloquea), `cuelga X`, `rompe X`, `reto`; instrucciones del ratón y del portapapeles (`portapapeles`, `olvida portapapeles`); "Esta consola es un programa más, sin permisos. Lo que le pides lo hace FalOS, y si la rompes, lanza otra."

### shot4-memoria.png — `memoria` funciona
```
> memoria
Tengo 255 MB de memoria, en páginas de 4 KB.
de la BIOS y los aparatos        1024 KB
yo: código, pila y tablas        4592 KB
prestadas: tablas y lo que escribes   3492 KB
libres                           246 MB
Presto una página, escriben en ella, me la devuelven y se la presto
a otro: le llega en blanco.
Y el procesador hace cumplir esto, también a mí:
sí  mi código es de solo lectura
sí  los datos no se pueden ejecutar
sí  la dirección 0 no existe
```

## Cierre
QEMU se cerró limpio con `quit` por QMP. Ningún archivo de ECO tocado, nada instalado, sin red ni Tor.

## Archivos de evidencia
- `shot1-arranque.png` (original QMP, formato PPM con extensión .png), `shot1-arranque-real.png` (PNG real)
- `shot2-tras-intro.png` / `shot2-tras-intro-real.png`
- `shot3-ayuda.png` / `shot3-ayuda-real.png`
- `shot4-memoria.png` / `shot4-memoria-real.png`
- `serial.log`, `qmp_driver.py`, `disco-test.img` (copia de trabajo)
- Evidencia previa de la descarga: `EVIDENCIA.md`

## Siguiente paso real
FalOS funciona. Lo siguiente, si Joni quiere, por orden de sencillo a difícil:
1. `lanza serpiente` (el juego) y `lanza fal` (programar dentro de FalOS) — sin red, como ahora.
2. Con red: añadir `-nic user,model=ne2k_pci` (orden del README) y probar `ping`, `busca`, `web` — esto sí saca tráfico a internet, conviene decirlo antes.
3. El `reto`: intentar romperlo (`lanza espia`, `rompe ...`) — es lo que el propio FalOS invita a hacer.
4. Tor dentro de FalOS — lo más avanzado; necesita red y tiempo.
