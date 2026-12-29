# FalOS: persistencia tras reiniciar + ejemplo veces — PROBADO DE VERDAD (2026-12-29, 01:43–01:47 CET)

Carpeta: ~/workspace/falos-test/. QEMU 8.2.2 (siguió instalado tras la reinstalación del 28 dic ~22:51 CET; esta vez la máquina NO se había reiniciado). Disco de trabajo: disco-test2.img (con `holaeco` guardado; SHA-256 antes de arrancar: 897117ac…, igual que tras la prueba anterior; disco.img original intacto: abaf354d…).

Orden de arranque (sin IOMMU, máquina pc por defecto, la que ve el disco):

```
qemu-system-x86_64 -cpu max -m 256 -kernel sistema.bin -drive file=disco-test2.img,format=raw,if=ide \
  -nic none -display vnc=:0 -qmp unix:qmp.sock,server,nowait \
  -serial file:serial4.log -pidfile qemu.pid -daemonize
```

## Memoria

Disponible antes de arrancar: 350 MiB (justo en el umbral de parada, no por debajo). Durante la prueba: 372–399 MiB. Tras cerrar QEMU: 452 MiB. Sin cuelgues ni falta de memoria.

## 1. holaeco sigue guardado tras reiniciar: SÍ

- La propia pantalla de bienvenida lo anuncia: "Han vuelto del disco 1 programa que hiciste aquí. Míralo en: programas".
- Log serie: "hecho vuelve: holaeco 1239".
- `lanza holaeco` → "holaeco: 1239 bytes, hecho aquí. Nace sin permisos, en su propia caja." Ventana "1 holaeco" con "ola, soy co, programado dentro de al" (el matiz conocido: QMP sendkey se come las mayúsculas) y "ime un numero".
- `tareas`: 1 holaeco, "durmiendo", 112 KB.
- `teclado 1` + contestar `7` → "ime un numero7", "l doble es", **"14"**, **"s mayor que 10"**. Ventana: "1 holaeco ya no corre". Consola: "holaeco ha terminado." Log serie: "hecho aqui: holaeco", "holaeco recibió 2 teclas".
- **Resultado: el programa guardado en la sesión anterior sigue ahí tras reiniciar y calcula igual: 7 × 2 = 14, mayor que 10, rama correcta.**

## 2. Ejemplo veces (guardar/leer): SÍ funciona

- `lanza veces` → "veces: 22 KB leídos del disco. Nace sin permisos, en su propia caja." Y el permiso: "veces quiere guardar 2 bytes en el disco, en veces.dat, cifrados. Si le dejas: deja 1. Si no: niega 1. Hasta que me contestes, espera. Y escondo las ventanas, para que ninguna tape esto ni pinte una falsa."
- `tareas`: 1 veces, "pide permiso", 132 KB.
- `deja 1` → "veces puede guardar en su archivo hasta que se cierre." Barra superior: "veces escribe en el disco". La ventana de veces muestra: "Me has lanzado 1 vez. Lo apunto en veces.dat."
- `lee veces.dat` → devuelve el contenido cifrado tal cual: "FAL1C DGaE??m d??? 6v?%J*_#)?T??z" (cabecera FAL1C + texto cifrado). Log serie: "veces guardó en el disco: 2", "archivo leido: 50".
- `disco` → lista veces.dat de 50 B, junto a todos los programas (veces.prg 23295 B, tor.prg 1802867 B, web.prg 1117619 B, serpiente.prg 70399 B, fal.prg, espia.prg, ladron.prg, trampa.prg, impostor.prg, falsario.prg, curioso.prg, chivato.prg, fisgon.prg, mandon.prg, etc.), llave.sis 36 B, hechos.sis 96 B. "Lo ha leído un programa sin permisos, que solo toca ocho puertos."
- **SHA-256 de disco-test2.img tras la prueba: 3114a81d… (cambió de 897117ac…): lo guardado persistió en la imagen.**

## Cierre

QEMU cerrado limpio con `quit` por QMP. Nada instalado, ningún archivo de ECO tocado, sin red ni Tor. Nada inventado: hay 9 capturas nuevas (shot17–shot25, con sus -real.png), el log serie serial4.log y el disco modificado como pruebas.

## Siguiente paso real

- Con red (`-nic user,model=ne2k_pci` en la orden sin IOMMU): `ping`, `busca`, `web`. Esto sí saca tráfico a internet; avisar antes.
- Después: el `reto` — los programas del reto ya están en el disco (espia.prg, ladron.prg, trampa.prg, impostor.prg, falsario.prg, curioso.prg, chivato.prg, fisgon.prg, mandon.prg, desborda.prg, gigante.prg, fuera.prg, corto.prg, disfraz.prg, cuelga, rompe) — y Tor dentro de FalOS (`tor.prg` está en el disco).
- Nota: la ventana de veces seguía abierta al cerrar QEMU; no afecta a nada.
