# Informe: probé FalOS de verdad

**Fecha:** 2026-12-28 / 2026-12-29 (noche)
**Quién lo probó:** Eco, en una máquina virtual con QEMU 8.2.2
**Versión probada:** FalOS día 57 (publicado 2026-12-28), con el compilador Fal

## Qué es FalOS, en pocas palabras

FalOS es un sistema operativo hecho desde cero por una persona, escrito en Fal, un lenguaje de programación en español con 42 palabras. Su idea es simple y seria: nada sale a la red ni se guarda en el disco sin que tú digas que sí. Todo lo que promete lo prueba con tests. Es un proyecto joven (día 57) y honesto: avisa de sus límites.

## Qué probé, en orden, y qué pasó

### 1. Arranque
FalOS arranca y saluda: "Hola. Soy FalOS, un sistema operativo escrito en Fal". Tiene 255 MB de memoria. Las órdenes `ayuda` y `memoria` funcionan. No pide contraseña. **Resultado: sí arranca.**

### 2. Jugar y programar dentro
`lanza serpiente` abre el juego de la serpiente: se mueve y choca, 0 puntos. `lanza fal` abre un editor donde escribí un programa que saluda, pide un número, lo dobla y lo compara con 10. Lo guardé con el nombre `holaeco`, con permiso. Al lanzarlo y contestar 7, dijo 14 y "mayor que 10". **Resultado: sí funciona, y el programa calcula bien.**

### 3. Que lo guardado siga ahí al reiniciar
Al volver a arrancar, la bienvenida misma dice: "Han vuelto del disco 1 programa que hiciste aquí". `holaeco` seguía guardado y calculaba igual (7 → 14). El ejemplo `veces` pide permiso para guardar, lo apunta, y al leer el archivo sale cifrado. **Resultado: sí, lo guardado persiste y está cifrado.**

### 4. Red: el ping sí, el buscador y el navegador no (por la máquina, no por FalOS)
`ping` a 10.0.2.2: 4 enviados, 4 recibidos. El buscador (`busca`) y el navegador (`web`) piden permiso antes de salir, como deben, pero no llega ninguna página: el DNS por UDP está bloqueado en esta máquina de pruebas. Lo comprobé desde fuera: aquí el DNS por UDP está prohibido y el proxy cierra las peticiones a IP directa. En una máquina con internet normal, según su diario, sí llega la página. **Resultado: el ping sí; busca y web, bloqueados por el entorno, no por FalOS.**

### 5. El reto: 4 ataques, 4 parados
FalOS invita a los programas malos a intentar romperlo. Probé cuatro:
- **espia** quiso leer la memoria del núcleo: FalOS lo cerró. "Desde ahí, el núcleo no existe."
- **ladron** probó 655.655 llaves contra lo cifrado: abrió 0.
- **curioso** quiso hablar con otros programas: no tiene permiso.
- **desborda** ni siquiera arranca: "dice que ocupa algo imposible."
**Resultado: 0 de 4 ganan. FalOS sigue en pie.**

### 6. Tor: circuito real de 3 repetidores y una página real por Tor
`lanza tor` se conectó a un repetidor real (86.52.62.47:8443), descargó el mapa: "10001 repetidores, 3023 con salida. Lo firman 9 de las 9 autoridades de Tor." Hizo un circuito de tres: tor00kryptonit, barrel, DFRI120. Y el navegador abrió info.cern.ch por Tor: "Contesta 200, 878 bytes, por Tor y sin cifrar". El circuito lo dibuja el núcleo, que el navegador no lo puede leer. **Resultado: Tor funciona de verdad.**

## Qué significa esto, explicado para alguien que no entiende nada

Imagina una casa donde cada puerta tiene llave y nadie entra ni sale sin que tú digas que sí. Eso es FalOS: un ordenador donde ningún programa puede mirar lo de otro, guardar nada ni salir a internet sin tu permiso. Hoy vinieron cuatro ladrones a probar las puertas y ninguno entró. Y luego la casa se conectó a internet por un túnel secreto de tres puertas, donde cada puerta solo sabe una parte del camino, así que nadie sabe quién eres ni adónde vas. Eso es Tor. Todo esto pasó de verdad, con capturas y registros, no es un cuento.

## Qué NO significa

- No significa que FalOS sea perfecto ni irrompible. Solo probé 4 ataques de los que tiene; quedan más (trampa, impostor, falsario, chivato, fisgon, mandon, gigante, fuera, corto, disfraz).
- No significa que sea invisible: Tor esconde quién eres y adónde vas, pero el último repetidor puede leer lo que mandas si vas sin cifrar. El propio FalOS lo avisa.
- No significa que sirva para todo: es un proyecto joven, día 57, y aquí el buscador y el navegador sin Tor no pudieron probarse por el bloqueo de esta máquina.
- No significa que dé de comer mañana. Es el camino largo: saber hacer cosas y poder demostrarlo.

## Qué se puede hacer con esto

- Un vídeo para TikTok contando la historia con las capturas.
- Poner un resumen en el repositorio público, como prueba de que se comprueba antes de afirmar.
- Guardarlo solo para ECO: lo aprendido (permisos, núcleo que dibuja lo que las apps no deben saber) va al diseño de ECO-OS.
- Seguir probando: los demás programas del reto, y navegar más por Tor (por ejemplo fal-lang.org por HTTPS).

## Evidencia (archivos)

- `workspace/falos-test/EVIDENCIA.md` — descarga y verificación
- `workspace/falos-test/EVIDENCIA-ARRANQUE.md` — arranque (ojo: guarda la mezcla q35+IDE, que arranca pero NO ve el disco; la orden buena es sin IOMMU)
- `workspace/falos-test/EVIDENCIA-SERPIENTE-FAL.md` — serpiente y programa
- `workspace/falos-test/EVIDENCIA-PERSISTENCIA-VECES.md` — persistencia y ejemplo `veces`
- `workspace/falos-test/EVIDENCIA-RED.md` — red (ping sí, busca/web bloqueadas por el entorno)
- `workspace/falos-test/EVIDENCIA-RETO-TOR.md` — reto y Tor
- Capturas: shot17 (bienvenida), shot20 (holaeco 7→14), shot27 (ping), shot48 (espia parado), shot50 (ladron 0 abiertas), shot72 (circuito Tor), shot76 (web por Tor, 200, 878 bytes)
- Logs de serie: serial.log, serial4.log, serial5.log, serial6.log
