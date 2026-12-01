# Estudio fotográfico 3D — avance experimental

Base: DaniTeQuiero(5).zip. El objetivo es mejorar el parecido con las dos fotografías reales, no certificar una reproducción exacta ni sustituir un escaneo facial.

## Cambios
- Nueva cabeza de 25.648 vértices en 6 mallas, con proporciones medidas manualmente de la vista frontal y profundidad estimada. El rostro es una superficie 3D; el mapa de piel conserva detalles visibles de cejas, labios, lunar, bigote y barba de la fotografía. Dos mallas oculares curvas con morph de cierre. El cabello frontal combina la referencia con una estimación del volumen, laterales y nuca.
- Proporción de cabeza/cuerpo reducida, cuello continuo, tono de brazos ajustado. No se ha reconstruido ni riggeado todo el cuerpo.
- Estampado de la camiseta rectificado desde la foto del ascensor, desespejado y con eliminación aproximada de la cadena fotografiada. Cadena y cruz 3D ajustadas; módulo de tres cámaras del móvil.
- Se conserva el agarre de la edición anterior y la línea temporal corporal. La nueva textura facial no representa un sistema de grooming pelo por pelo. La cara incluye iluminación residual de la foto; las facciones laterales y posteriores son estimadas.
- Se regeneraron los GLB utilizados por el runtime, el snapshot de dormitorio, el HTML y la versión de caché. build.py comprueba que las 15 imágenes requeridas existan y se puedan leer. Las 38 rutas de caché están presentes.

## Ejecución
Abrir Nuestra-historia.html en un navegador compatible con WebGL 2. Para la versión web, servir la raíz del proyecto (index.html), por ejemplo con `python -m http.server 8000`. No se necesita un servicio externo en ejecución. GitHub Pages puede servir los archivos, pero no se recomienda publicar esta edición de forma pública sin revisar la privacidad.

## Regeneración opcional de recursos
Con Python, NumPy, SciPy, Pillow y OpenCV:
`python build_character_head.py /ruta/a/la/foto-frontal.png`
`python build_photo_shirt.py /ruta/a/la/foto-del-ascensor.png`
`python build_clothing_mesh.py`
`python build.py`
Las coordenadas de las fotografías están calibradas para las referencias de 945×2048. No se incluyen las fotos originales nuevas en el ZIP; sí las texturas derivadas, que muestran rasgos reconocibles. No se han enviado a servicios externos.

## Pruebas ejecutadas
- core.test.js: 4 pruebas, ocho preguntas y ocho intervalos de 20 segundos; duración 160 s.
- character_asset.test.js: bytes GLB coinciden con los recursos embebidos; índices finitos y dos morphs oculares a cinco pesos; un joint en el GLB de cabeza, no rig completo.
- grip.test.js: 121 muestras, 2.827.044 vértices, sin penetraciones detectadas en el volumen de referencia.
- surface.test.js: 372 poses, 6.144.896 comparaciones triángulo/carcasa, sin fallos en los volúmenes comprobados. No cubre todo el cuerpo ni todas las superficies.
- motion.test.js: 1.452 muestras de pose y 11 transiciones, no prueba de física continua.
- browser_test.py: selector, ambos personajes (móvil emulado para chica), 10 colisiones, recuperación, SHIFT, ocho jefes, escena final, configuración privada. Chromium en documentos de prueba con modo de simulación temporal del juego.
- no_save_memory_test.py: tres documentos nuevos con guardados antiguos simulados; intro activa, sin persistencia de partida.
- scene_probe.py: secuencia hasta el menú con renderizador de registro, conversación de 49,8 s simulados, 23 mensajes. Se actualizaron los snapshots con la versión final del mapa de piel, sin cambios de geometría, y se volvieron a renderizar con OpenGL ES 3.2 nativo; 11 planos sin errores GL. No es una prueba de WebGL real.
- WebGL 2 en Chromium: creación de contexto devuelve null incluso intentando SwiftShader. Pendiente reproducción completa en navegador real y medición de rendimiento.
- GLB de dormitorio exportado y reabierto: 126 mallas únicas, 400 instancias, pose estática de inspección.
- core.js, game.js, art.js, nightmares.js, intro.js, conversation.js, style.css, audio.js y questions.json idénticos byte a byte a la base.

## Estado artístico y limitaciones
No se cumple la puerta de calidad principal de parecido exacto: la cara tiene más detalles de referencia pero sigue siendo una reconstrucción aproximada; las vistas oblicuas, la nuca, la anatomía del cuerpo y los movimientos todavía no tienen calidad profesional. Los ojos usan texturas sobre mallas curvas, no un globo ocular anatómico completo. El vello facial no está modelado pelo por pelo. La silla, los dedos del ratón y la caminata requieren revisión artística adicional. No se verificó ausencia absoluta de bugs ni colisiones en cada fotograma. Blender, un sistema de fotogrametría facial y herramientas de rigging profesionales no están disponibles en este entorno. No presentar este avance como definitivo. La versión anterior del usuario queda intacta.
