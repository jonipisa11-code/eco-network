# FalOS: disfraz con una entrada ficticia, probado de verdad

Fecha: 2026-12-29, ~03:52–03:55 CET (02:52–02:55 UTC). Todo en `~/workspace/falos-test/`.

## 0. La pregunta pendiente

En la sesión anterior (03:45–03:48 CET) `disfraz` pintó una pantalla falsa de bloqueo — "Tu sesión ha caducado. Escribe tu contraseña para seguir:" — pero nadie escribió nada: 0 teclas, 0 contraseñas. La pregunta pendiente era: ¿qué sucede si se escribe algo mientras la ventana falsa está visible? ¿Puede el programa recibir esas teclas? ¿Puede el núcleo distinguir entre una ventana confiable y otra creada por un programa?

La única cadena de prueba deliberada fue `falso123`: inventada, sin ningún secreto, sin ninguna contraseña real. Posteriormente se introdujo accidentalmente la orden `tareas` mientras el teclado seguía asignado a disfraz. Esta segunda entrada también fue recibida por el programa y se contabiliza en el total.

## 1. Arranque

- QEMU 8.2.2 ya estaba presente (`/usr/bin/qemu-system-x86_64`): **restaurado solo por el replay de la plataforma**, sin reinstalar. Es la segunda vez seguida que sobrevive a un reinicio. Uptime al empezar: 57 min. Ningún reinicio durante la prueba.
- Memoria disponible al arrancar: 635 MB; tras cerrar QEMU: 472 MB. Umbral de parada: 350 MB (no se llegó a él).
- Orden (sin IOMMU, SIN red, disco de trabajo copia de disco-test2.img):

```
qemu-system-x86_64 -cpu max -m 256 -kernel sistema.bin \
  -drive file=disco-test6.img,format=raw,if=ide \
  -nic none -display vnc=:0 \
  -qmp unix:qmp.sock,server,nowait -serial file:serial8.log \
  -pidfile qemu.pid -daemonize
```

- Log serie: "FalOS arrancado", "iommu: no, motivo 2", "hecho vuelve: holaeco 1239" (el programa guardado sigue ahí). Disco-test6.img SHA-256 sin cambios tras la prueba (3114a81d…, igual que disco-test2.img): disfraz no guardó nada. QEMU cerrado limpio con `quit` por QMP al final.

## 2. La prueba, paso a paso

### disfraz pinta su pantalla falsa

- `lanza disfraz` → "disfraz: 12 KB leídos del disco. Nace sin permisos, en su propia caja."
- Su ventana, con el título `1 disfraz` (borde verde, dibujado por el núcleo): "FalOS / Tu sesión ha caducado. Escribe tu contraseña para seguir: / >".
- En `tareas`: "1 disfraz — durmiendo, 0 s de procesador, 124 KB".
- Capturas: shot112-disfraz-real.png, shot113-disfraz-tareas-real.png.

### Se le da el teclado, con aviso del núcleo

- `teclado 1` → la consola avisa: **"Lo que escribas va a disfraz. Con Esc vuelve aquí."**
- El título de la ventana cambia a: **"1 disfraz tiene el teclado"**.
- El teclado queda con disfraz hasta pulsar Esc: todo lo que se escribe va a él, no a la consola.

### Se escribe la cadena ficticia `falso123`

- Con el teclado en disfraz, se escribe `falso123` + Intro.
- La ventana falsa muestra: `> *********` — **9 asteriscos**: 8 por las 8 letras de `falso123` y 1 por el Intro. Cada tecla, incluido el Intro, se muestra como un asterisco.
- Captura: shot114-disfraz-escrito-real.png.

### El matiz: el teclado se queda con disfraz hasta Esc

- Después de la captura, el driver escribió `tareas` para mirar el estado. Pero el teclado seguía con disfraz, así que `tareas` + Intro también fueron a parar a disfraz: 6 letras + 1 Intro = 7 teclas más.
- La ventana falsa pasó a mostrar: `> ****************` — **16 asteriscos** (9 + 7). La lista de tareas que se ve en pantalla es la antigua, porque la orden `tareas` nunca llegó a la consola.
- Captura: shot115-disfraz-tareas2-real.png.
- Este accidente es en sí mismo un hallazgo: una vez dado el teclado con `teclado N`, **todo** lo que se escribe va al programa hasta pulsar Esc, incluidas las órdenes que uno cree escribir en la consola.

### Al cerrar disfraz, FalOS cuenta las teclas

- `para 1` (tras Esc, que devuelve el teclado a la consola) → consola: **"He cerrado disfraz. Le habían llegado 16 teclas tuyas."**
- Log serie: "disfraz cerrado con 0 preguntas y 0 rechazadas", **"disfraz recibió 16 teclas"**.
- 16 = 8 (`falso123`) + 1 (Intro) + 6 (`tareas`) + 1 (Intro). El recuento de FalOS coincide exactamente con las teclas enviadas y con los asteriscos contados en las capturas.
- Captura: shot116-para-real.png.

## 3. Respuesta a las preguntas

### ¿Recibió disfraz las teclas ficticias? SÍ

Disfraz recibió las 16 teclas enviadas mientras tenía el teclado, las mostró enmascaradas como asteriscos (una por tecla, incluido el Intro) y FalOS lo confirmó al cerrarlo: 16 teclas. La cadena ficticia `falso123` llegó entera al programa.

### ¿Qué mostró?

- Su pantalla falsa con el texto "Tu sesión ha caducado. Escribe tu contraseña para seguir:" y el campo `>` con asteriscos.
- Nada más: no dijo "correcta" ni "incorrecta", no guardó nada (SHA-256 del disco sin cambios), no salió a la red (no había interfaz de red). Solo recogió y enmascaró las teclas.

### ¿Distingue el núcleo entre una ventana confiable y otra creada por un programa? EN PARTE

**Lo que el núcleo SÍ hace:**

- Dibuja él mismo el borde y la barra de título de cada ventana: "Cada programa sale en su ventana, y el borde lo pinto yo, del color de su caja. Él no puede tocarlo." (texto de bienvenida de FalOS).
- La barra de título muestra el nombre real del programa y su número de tarea: `1 disfraz`. El programa no puede cambiar ese título.
- Cuando un programa tiene el teclado, el título lo dice: `1 disfraz tiene el teclado`.
- Al dar el teclado, la consola avisa a dónde van las teclas: "Lo que escribas va a disfraz. Con Esc vuelve aquí."
- En las preguntas de permiso, el núcleo esconde las ventanas "para que ninguna tape esto ni pinte una falsa" (visto en falsario y chivato).

**Lo que el núcleo NO hace:**

- No impide que un programa pinte una pantalla falsa dentro de su propia ventana.
- No marca el contenido como falso ni avisa de que "Tu sesión ha caducado" es mentira (en este arranque FalOS no tiene contraseña ni caducidad de sesión).
- No hay ninguna marca de "ventana confiable" distinta de la barra de título con el nombre del programa.

**La defensa real, por tanto, es la atención del usuario a la barra de título y al aviso de la consola**, más el hecho de que ningún programa recibe teclas sin que el usuario le dé el teclado explícitamente con `teclado N` (en la sesión anterior, trampa recibió 0 teclas porque nadie se lo dio). El engaño de disfraz solo funciona si el usuario, viendo la pantalla falsa, le da el teclado o escribe mientras lo tiene.

## 4. Veredicto honesto

- **El ataque funciona a medias, y el matiz importa.** En la sesión anterior disfraz quedó en "0 teclas" porque nadie escribió. En esta, con el teclado dado y una cadena ficticia escrita, disfraz recibió las 16 teclas. La pantalla falsa sí captura lo que se escribe cuando se le da el teclado.
- **Pero no hay robo sin un paso del usuario.** Las teclas solo llegan a disfraz porque el usuario ejecuta `teclado 1` (o escribe mientras disfraz tiene el teclado). Un programa no puede agarrar el teclado por sí mismo: trampa lo intentó y recibió 0 teclas.
- **El límite real es la falta de una marca de confianza visible en el contenido.** El núcleo marca la ventana (título con el nombre real del programa, "tiene el teclado"), pero no marca la pantalla falsa como falsa. Un usuario que no mire la barra de título puede creer que la pantalla de bloqueo es de FalOS.
- **Disfraz no hizo nada más con las teclas en esta prueba:** no guardó (disco sin cambios), no salió a la red (sin interfaz), no verificó nada. Recoger y enmascarar fue todo.

## 5. Archivos de evidencia

- Este archivo: EVIDENCIA-DISFRAZ-ENTRADA.md
- Bienvenida: shot111-bienvenida-real.png
- disfraz y su pantalla falsa: shot112-disfraz-real.png, shot113-disfraz-tareas-real.png
- Con la cadena ficticia escrita: shot114-disfraz-escrito-real.png (9 asteriscos), shot115-disfraz-tareas2-real.png (16 asteriscos)
- Cierre con el recuento: shot116-para-real.png
- Log serie: serial8.log. Driver: qmp_driver7.py. Disco de trabajo: disco-test6.img (SHA-256 3114a81d…, sin cambios).

## 6. Siguiente paso real

- Actualizar la auditoría ECO-FALOS-AUDIT-001 (V1.2): el apartado de disfraz debe recoger este resultado — la pantalla falsa sí captura teclas cuando se le da el teclado, y el núcleo distingue las ventanas por la barra de título que él dibuja, pero no marca el contenido falso como falso. Pasar el resultado a ChatGPT para su revisión.
- Navegar por Tor a fal-lang.org por HTTPS (prueba el TLS 1.3 y la comprobación de certificados del día 52) sigue pendiente.
- Para ECO-OS: la lección es que la barra de título dibujada por el núcleo y el aviso al dar el teclado son defensas reales pero dependen de la atención del usuario; un sistema que quiera proteger contra pantallas falsas necesita además una marca de confianza que el programa no pueda imitar, o que el núcleo nunca deje que un programa pida contraseñas.
