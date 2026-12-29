# FalOS — prueba real, día 57 (2026-12-28, 22:12–22:13 CET)

Carpeta de pruebas: `~/workspace/falos-test/` — nada fuera de ella. No se instaló nada, no se tocó ningún archivo de ECO, no se ejecutó `fal --probar`, no se usó Tor ni red salvo la descarga de GitHub.

## 1. Herramientas disponibles aquí

| Herramienta | Resultado |
|---|---|
| git | 2.43.0 — sí |
| go | NO está instalado (no hizo falta: no se compiló nada) |
| QEMU | NO existe en el sistema (`qemu-system-*` no aparece en /usr/bin, /usr/local/bin ni /opt). `apt-cache policy qemu-system-x86` no devuelve nada. |
| curl / wget | sí (8.5.0 / 1.21.4) |
| Memoria | total 7.997 MB; libre 152 MB; disponible 313 MB |

## 2. Descargado de Releases (NissanBoss/FalOS, tag dia-57, publicada 2026-12-28T15:15:26Z)

Release construida por GitHub desde el commit 40217838847b1408d73a09efc452f21715ae882d, tras pasar las pruebas de arranca.yml. 30 releases en total; dia-57 es la última.

| Archivo | Tamaño | SHA-256 (de sha256.txt) | Verificación |
|---|---|---|---|
| sistema.bin (núcleo) | 4.255.592 bytes (~4,1 MB) | f47eb49e748ac038f74528a82825ed8aaa62b3e0fc37facf82ef33211ef15a84 | OK |
| disco.img (disco para QEMU) | 6.291.968 bytes (~6,0 MB) | abaf354d83efc86c0e88ad3a847c1756322544ed5b933a7d5b6cc97cfcb51bba | OK |
| fal-linux (compilador de Fal para Linux) | 11.969.992 bytes (~11,4 MB) | 18168b6c86dc5c463db2e3ce69b6dc8b05e2d42c7568973736e0cee82f8bea06 | OK |
| sha256.txt | 539 bytes | — | — |
| huella.txt | 65 bytes, contenido `62968e77939c1c1286b8e905e1f9166db3122143cb895a60873617bc17c8ddec` | eda2422a7ec4d086aef3ec70adeefa8f3086ae8170cc3d1f89d13e5bb03f2b42 | OK |

Las 3 entradas FAILED de `sha256sum -c` son archivos que NO se descargaron (falos.iso, fal-windows.exe, fal-mac). No es un error: solo se descargaron los 3 necesarios para QEMU + Linux.

Tipos verificados con `file`:
- `sistema.bin`: data (binario del núcleo, sin cabecera reconocible)
- `disco.img`: data (imagen de disco)
- `fal-linux`: ELF 64-bit LSB executable, x86-64, Go BuildID, dinámico, no stripped

No se descargó `falos.iso` (22,3 MB, para pendrive) porque no hace falta para la prueba en QEMU.

## 3. Compilador de Fal: SÍ funciona aquí

`./fal-linux --ayuda` responde al instante (salida guardada en `fal-ayuda.txt`):

```
Fal sin publicar - el lenguaje de programacion mas facil del mundo.

  fal programa.fal        ejecuta un programa
  fal                     abre la consola interactiva
  fal --empaqueta programa.fal   hace un ejecutable que funciona sin Fal
  fal --version           dice que version es esta
  fal --probar [carpeta]  ejecuta el banco de pruebas
  fal --editor [carpeta]  genera el coloreado para VS Code
  fal --nucleo sistema.fal   lo compila a una imagen que arranca sin sistema
  fal --arranca sistema.fal  lo compila y lo arranca en QEMU
```

`./fal-linux --version` responde `Fal sin publicar` (guardado en `fal-version.txt`).

No se ejecutó `fal --probar` (el 26 de diciembre se quedó atascado 16 minutos) ni la consola interactiva (se quedaría esperando entrada).

## 4. Arranque de FalOS en QEMU: NO SE PUDO PROBAR — PARADA

Dos bloqueos independientes, tal como marcaban las condiciones de parada:

1. **No hay QEMU.** No existe ningún binario `qemu-system-*` en esta máquina y la consulta a apt no devuelve el paquete. `fal --arranca` lo necesita y no se puede usar.
2. **No alcanza la memoria.** FalOS corre con 256 MB, pero esta máquina tiene solo 152 MB libres (313 MB disponibles). QEMU necesitaría los 256 MB del invitado más su propio consumo, por encima de lo disponible. Forzarlo arriesgaría matar la máquina de ECO.

No se borró nada para hacer hueco, como pedía la tarea. No se inventó ningún resultado de arranque: `ayuda` dentro de FalOS NO se pudo ejecutar porque FalOS no llegó a arrancar.

## 5. Archivos de evidencia (todos en ~/workspace/falos-test/)

- `sistema.bin`, `disco.img`, `fal-linux`, `sha256.txt`, `huella.txt` — descargados y verificados
- `releases.json` — lista completa de las 30 releases (604.893 bytes)
- `fal-ayuda.txt` — salida de `--ayuda`
- `fal-version.txt` — salida de `--version`
- `EVIDENCIA.md` — este archivo

## 6. Siguiente paso real

Para arrancar FalOS de verdad hace falta una de estas dos cosas:

- **A. Instalar QEMU en esta máquina** (`apt install qemu-system-x86`, siendo root — aquí el usuario es root, uid 0) y liberar memoria cerrando trabajo pesado antes de arrancar. Riesgo: la RAM seguiría muy justa (313 MB disponibles frente a ~300 MB necesarios). Necesita una decisión explícita: instalar está prohibido en esta tarea, no en general.
- **B. Probarlo en otra máquina con más memoria** (el móvil de Joni no; un ordenador con al menos 1 GB libre, o una máquina virtual nueva en otro sitio). Los archivos ya están descargados y verificados, listos para copiar: `sistema.bin` + `disco.img` + el comando QEMU que indica el diario.

Sin QEMU no hay arranque posible, ni compilando Fal desde el código (además falta Go). El compilador, en cambio, ya está probado y funciona.
