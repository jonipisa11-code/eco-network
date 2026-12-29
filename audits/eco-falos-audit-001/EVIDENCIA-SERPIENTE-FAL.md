# FalOS: serpiente y programar dentro — PROBADO DE VERDAD (2026-12-28, 22:52–22:57 CET)

Carpeta: ~/workspace/falos-test/. QEMU 8.2.2 (reinstalado por el agente padre tras el reinicio de la VM, que borró la instalación anterior de /usr). Archivos intactos y verificados: sistema.bin f47eb49e…, disco.img abaf354d…. Copia de trabajo: disco-test2.img (SHA-256 inicial igual al original; CAMBIÓ a 897117ac… tras la prueba: lo guardado persistió en la imagen).

## Memoria

Disponible antes de arrancar: 389 / 397 / 417 MiB en tres medidas (fluctúa alrededor del umbral de ~400 MB; la tarea del padre lo daba en 435 MB). Tras arrancar QEMU: 337 MiB. Tras cerrar QEMU: 423 MiB. El arranque costó ~70 MB de disponible. No hubo cuelgues ni falta de memoria.

## El fallo del primer arranque (22:52 CET) y su arreglo

La orden de EVIDENCIA-ARRANQUE.md (q35 + intel-iommu + `-drive file=disco-test2.img,format=raw,if=ide`) arranca FalOS, pero `lanza serpiente` contestó: **"No hay ningún disco conectado."** Y `teclado 1` contestó: "No hay ningún programa con ese número. Mira: tareas". Las flechas fueron a la consola y por el historial reapareció "lanza serpiente" en el prompt.

Causa (README de NissanBoss/FalOS, leído entero en la sección de red): el README documenta DOS órdenes y nunca la mezcla usada:
- Sin IOMMU (máquina pc por defecto): `qemu-system-x86_64 -cpu max -kernel sistema.bin -drive file=disco.img,format=raw,if=ide -nic user,model=ne2k_pci` — el disco va como unidad IDE.
- Con Intel + IOMMU (q35): `qemu-system-x86_64 -m 512 -machine q35 -cpu max -device intel-iommu,intremap=on -kernel sistema.bin -initrd disco.img -nic user,model=e1000e` — el disco va como **initrd**, no como unidad IDE.

En q35 la unidad IDE cae en el controlador AHCI y el controlador de disco de FalOS (puertos 496–503, el ATA clásico) no la ve. El agente anterior tomó el disco de la primera orden y la base q35+IOMMU de otra sección: esa mezcla no funciona.

Arreglo: arrancar con la orden sin IOMMU (máquina pc por defecto):

```
qemu-system-x86_64 -cpu max -m 256 -kernel sistema.bin -drive file=disco-test2.img,format=raw,if=ide \
  -nic none -display vnc=:0 -qmp unix:qmp.sock,server,nowait \
  -serial file:serial3.log -pidfile qemu.pid -daemonize
```

Log serie: "FalOS arrancado", "iommu: no, motivo 2", "ratón listo", "pantalla lista". `disco` listó el contenido (carta.txt, receta.txt, programas.txt y ~30 .prg: serpiente.prg 70399 B, fal.prg 354743 B, tor.prg, web.prg, veces.prg, etc.) y añadió: "Lo ha leído un programa sin permisos, que solo toca ocho puertos."

## La serpiente: SÍ funciona

- `lanza serpiente` → ventana "1 serpiente", "SERPIENTE", puntos 0, mejor 0, "dame el teclado y pulsa una flecha para empezar". Consola: "serpiente: 68 KB leídos del disco. Nace sin permisos, en su propia caja."
- `teclado 1` → "Lo que escribas va a serpiente. Con Esc vuelve aquí." Título: "1 serpiente tiene el teclado".
- Flechas: la serpiente se movió (segmentos verdes en vertical) y se chocó: "te has chocado: 0 / Intro para otra". Puntos 0 (no comió nada antes de chocar). La segunda tanda de flechas no cambió nada (pantalla de fin de partida; solo Intro reinicia).
- Log serie: "serpiente leyó del disco: -3".
- Capturas: shot6-serpiente-real.png, shot7-serpiente-jugando-real.png, shot8-serpiente-jugando2-real.png (shot7 y shot8 idénticas: misma pantalla de fin de partida).

## Programar dentro de FalOS: SÍ funciona (con un matiz)

Programa escrito en el editor `fal` (10 líneas): saluda, pide un número, calcula el doble y dice si es mayor que 10.

- `lanza fal` → "fal: 346 KB leídos del disco. Nace sin permisos, en su propia caja." Ventana "2 fal".
- `teclado 2` → el editor recibió el teclado ("Escribe en Fal y pulsa Fin para compilarlo").
- **Matiz real: QMP sendkey se comió todas las mayúsculas.** El programa quedó con "ola, soy co, programado dentro de al" (Hola→ola, Eco→co, FalOS→al), "ime un numero" (Dime→ime), "l doble es" (El→l), "s mayor que 10" (Es→s). Las teclas con shift no llegaron. La lógica quedó intacta (las palabras clave de Fal son minúsculas), así que el programa compila y corre igual; solo el texto que imprime sale con las mayúsculas perdidas. Para escribir mayúsculas por QMP haría falta enviar "shift-h" y demás.
- Fin → pidió nombre; se llamó `holaeco`. Consola: "fal quiere guardar holaeco en el disco, cifrado: 1239 bytes y su código. Así seguirá ahí cuando reinicies. Si le dejas: deja 2. Si no: niega 2. Y escondo las ventanas, para que ninguna tape esto ni pinte una falsa."
- `deja 2` → "fal puede guardar" y el editor mostró "Compilando...".
- `lanza holaeco` → "holaeco: 1239 by..." (1239 bytes leídos), ventana "3 holaeco". Barra superior: "fal escribe en el disco".
- `teclado 3` + contestar `7` → la ventana mostró: "ola, soy co, programado dentro de al", "ime un numero7", "l doble es", **"14"**, **"s mayor que 10"**. Título final: "3 holaeco ya no corre". Consola: "holaeco ha termi..." (holaeco ha terminado).
- **Resultado: 7 × 2 = 14, y 14 > 10, rama correcta.** El programa completo (editar → compilar → permiso → guardar cifrado → lanzar → pedir dato → calcular → comparar → terminar) funcionó de verdad.
- Log serie: "estreno: holaeco 1239", "fal pide permiso para guardar holaeco", "llave.sis guardado: 36", "holaeco guardado en el disco: 1567", "hecho aqui: holaeco", "holaeco recibió 2 teclas".
- Capturas: shot9-fal-real.png, shot10-fal-editor-real.png, shot11-fal-fin-real.png, shot12-fal-nombre-real.png, shot13-antes-de-lanzar-real.png, shot14-permiso-real.png, shot15-holaeco-real.png, shot16-holaeco-numero-real.png. (Las shot*.png sin "-real" son PPM de QEMU, no PNG; las "-real.png" son las convertidas.)

## Cierre

QEMU cerrado limpio con `quit` por QMP. Ningún archivo de ECO tocado, nada instalado, sin red ni Tor. Nada inventado: hay 12 capturas, 2 logs serie y el disco modificado como pruebas.

## Siguiente paso real

- Volver a lanzar `holaeco` en otro arranque para comprobar que lo guardado sigue ahí tras reiniciar (el disco-test2.img ya lo contiene; bastaría arrancar y hacer `lanza holaeco`).
- Probar `lanza veces` + `deja 1` + `disco` + `lee veces.dat` (el ejemplo más corto del README para guardar/leer en disco).
- Con red (`-nic user,model=ne2k_pci` en la orden sin IOMMU, o q35+IOMMU con `-initrd` y e1000e): `ping`, `busca`, `web`. Esto sí saca tráfico a internet; avisar antes.
- Después: el `reto` (`lanza espia`, `rompe ...`) y Tor dentro de FalOS.
- Nota para el futuro: la orden de arranque CORRECTA con disco es la de máquina pc + IDE (o q35 + initrd). EVIDENCIA-ARRANQUE.md guarda la mezcla q35+IDE, que arranca pero no ve el disco: no usarla para nada que necesite disco.
