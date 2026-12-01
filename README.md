# Nuestra historia

Videojuego romántico 2D de ocho capítulos, inspirado en los runners laterales. El juego es autónomo, sin cuentas, APIs ni dependencias de ejecución externas.

## Jugar y regalar

1. Abre `Nuestra-historia.html` en un navegador de escritorio. Está diseñado para funcionar como archivo local; contiene los recursos del juego y las preguntas.
2. Las ocho respuestas definitivas están incorporadas: no necesitas configurar nada. Si deseas editarlas, usa Configuración y Exportar juego personalizado. Las respuestas son inspeccionables en el código de cualquier aplicación estática; comparte el archivo solo de forma privada.
3. Selecciona a Ella o Él y comienza. Espacio o ↑ = salto; segunda pulsación = doble salto; SHIFT izquierdo o derecho = agacharse; Esc = pausa. En móvil, toca el escenario o el control ↑ y mantén ↓ para agacharte.

La pregunta 1 admite A y C porque expresan la misma fecha. Las opciones se eligen con ratón, pantalla táctil o teclas A/B/C. La pregunta 7 tiene dos opciones. Durante la aventura, hay un jefe cada 40 segundos de carrera efectiva. Se guardan los jefes derrotados, corazones, tiempo activo y estado de avance. Una derrota recupera tres vidas y limpia los obstáculos del tramo, conservando el tiempo activo ya ganado para que el total de carrera permanezca en 320 segundos.

## Código fuente

- `index.html`: versión modular para alojar en un servidor estático.
- `questions.json`: configuración central, incluye `options` y `correct` (lista de letras aceptadas).
- `src/core.js`: máquina de estados, temporizador, validación de opciones, progreso.
- `src/game.js`: ciclo fijo de simulación, controles, colisiones, interfaz, guardado y final.
- `src/art.js`: escenarios, parallax, partículas, obstáculos y jefes pixelados procedurales.
- `src/audio.js`: música y efectos originales sintetizados con Web Audio.
- `assets/`: imágenes aportadas, versiones transparentes, atlas de sprites y metadatos de animación.
- `build.py`: empaqueta la versión autónoma, sin dependencias externas.
- `build_sprites.py`: genera atlas con rig 2D de las imágenes originales (requiere Pillow, NumPy y SciPy). Los atlas ya están generados; no es necesario ejecutar este script para jugar.
- `sw.js`: caché offline de la versión alojada (HTTPS o localhost).
- `tests/`: pruebas de lógica y navegador.

Se emplea JavaScript ES2020, Canvas 2D, CSS, LocalStorage y Web Audio en lugar de Phaser/Vite/TypeScript. Es una decisión para mantener el juego portable y evitar dependencias de ejecución o instalación. El arte ambiental y los jefes se dibujan mediante código; los personajes usan atlas de fotogramas obtenidos por segmentación y articulación de las imágenes adjuntas. No son sprites redibujados a mano ni animación artística de estudio.

### Editar desde el código

Edita `questions.json` y indica las letras válidas en `correct`, por ejemplo `["B"]`. No cambies el orden de las opciones sin actualizar la clave. Regenera el HTML autónomo con:

```bash
python build.py
```

La versión modular se puede ejecutar con Python 3 (sin instalar paquetes):

```bash
python -m http.server 8000
```

Abre `http://localhost:8000`. Puedes subir `index.html`, `questions.json`, `src/`, `assets/` y `sw.js` a GitHub Pages o Cloudflare Pages. No necesitas un proceso de compilación con npm. Para GitHub Pages, elige la rama y carpeta raíz en Settings > Pages; para Cloudflare Pages, usa un proyecto de sitio estático, sin comando de build. Para publicar solo la versión autónoma, renombra el archivo personalizado a `index.html` y publícalo. Las respuestas son públicas para cualquiera con acceso al HTML publicado.

Los archivos originales fueron proporcionados por el usuario; se incluyen para edición local. El resto del arte y sonido es procedural y no usa recursos de terceros.

## Pruebas del motor 2D

```bash
node tests/core.test.js
python tests/browser_test.py
```

La prueba de navegador requiere Python Playwright y Chromium instalado; por defecto utiliza `/usr/bin/chromium`. Prueba la ejecución del HTML en memoria con un almacenamiento simulado, porque las políticas del entorno bloqueaban tanto `file://` como `http://127.0.0.1`. La prueba avanza los pasos de simulación de 1/60 s de forma acelerada; no mide FPS reales. Las pruebas utilizan las respuestas definitivas incorporadas, sin configurar claves ficticias. Véase `PRUEBAS.md` para los resultados y límites.

## Introducción 3D real (esta edición)

La cinemática anterior de proyección Canvas 2D se ha sustituido por un renderizador WebGL 2 nativo con mallas trianguladas, cámara perspectiva, profundidad, materiales, UV, texturas, iluminación, sombras y articulaciones de volumen real. Three.js y Blender no estaban disponibles en el entorno de creación. No requiere dependencias externas de ejecución. El juego posterior sigue usando el Canvas 2D original.

- `src/webgl3d.js`: renderizador WebGL 2, matrices, geometrías, materiales y sombras.
- `src/scene3d.js`: habitación persistente, personaje articulado procedural, cámara y superficies de pantalla.
- `src/intro.js`: línea temporal, controles de conversación y transferencia al menú original.
- `modelos/dormitorio-personaje-pose.glb`: instantánea editable en formato GLB; incluye materiales y mallas, no rig ni animaciones GLB. Las animaciones se generan en JavaScript. No es un recurso necesario en ejecución.
- `capturas/3d-*.png`: renderizados independientes de los mismos datos de escena y shaders en OpenGL ES 3.2, no capturas del navegador.

Abre `Nuestra-historia.html` en Chrome o Edge con WebGL 2 habilitado (la primera vez pulsa el botón de inicio de la cinemática). Selecciona calidad de resolución baja/media/alta o automática. Tras los 23 elementos del chat pulsa Salir. Al terminar el juego 2D se activa y puedes iniciar la partida. Si WebGL 2 no está disponible, utiliza Omitir para acceder directamente a la versión 2D. Para repetir: Configuración → Volver a ver nuestra historia. Si el navegador bloquea el archivo local, ejecuta `python -m http.server 8000` desde esta carpeta y abre http://localhost:8000.

El dormitorio es una interpretación de la referencia. Los modelos son procedurales y las manos y el cuerpo se animan con segmentos y curvas articuladas, no con una malla humana profesional skinned. No se ha certificado calidad artística premium, ausencia de intersecciones, IK completo ni FPS. Véase PRUEBAS.md. Todos los recuerdos se guardan en local. Comparte en privado, no publiques las conversaciones y las respuestas en un alojamiento público.

## Refinado del personaje, móvil y conversación (esta versión)

- Se mejora el rostro, pelo, ropa y agarre mediante mallas 3D y texturas locales. Los dedos de cada mano se modelan como tubos continuos en las coordenadas del teléfono. La nueva tarjeta «Has respondido a su historia» con 🦋 precede al primer mensaje; no modifica los mensajes originales.
- Se ha renovado exclusivamente el indicador de introducción vista, para reproducir esta versión una vez; el progreso de la aventura 2D se conserva. La opción de repetir sigue en Configuración.
- La prueba `node tests/grip.test.js` verifica las mallas de dedos y muñecas en 121 poses. `python tests/scene_probe.py` comprueba la conversación y la secuencia con renderizador de registro; `python tests/render_egl.py` renderiza los datos de escena en OpenGL ES nativo (no WebGL de navegador). Véase PRUEBAS.md para el alcance exacto.
- `assets/butterfly.jpg` contiene un emoji rasterizado localmente a partir de Noto Color Emoji; `assets/shirt-print.jpg` procede de la referencia del usuario. No se distribuye ningún archivo de fuente tipográfica.

## Edición de continuidad
Abrir `Nuestra-historia.html` en un navegador con WebGL 2 y aceleración gráfica. La introducción 3D se reproduce una vez; se puede repetir desde Configuración. El HTML autónomo no requiere descargar dependencias. Alternativamente, ejecutar `python -m http.server 8000` desde esta carpeta y abrir `http://localhost:8000`. Los archivos del proyecto incluyen el motor nativo WebGL, los recursos, pruebas y capturas. Consultar PRUEBAS.md para distinguir las mejoras de las limitaciones. El GLB es una pose estática editable, no un personaje riggeado. No publicar la conversación privada.
