# Edición anatómica — cara, cuello y manos

Base: DaniTeQuiero-Fotografico-proyecto.zip, conservado intacto. Referencias faciales: las dos fotografías adjuntas por el usuario; se ha conservado la ropa derivada de la edición fotográfica anterior. No se incluyen las nuevas fotos originales completas.

## Cambios
- Cabeza: perfil mandibular y mentón ajustados, relieve nasal, pómulos y labios revisados; suavizado selectivo de la textura frontal conservando cejas, marca de la mejilla, bigote y barba. Proporciones ligeramente más anchas en el modelo renderizado. Sigue siendo un estudio 3D derivado de fotografías, no una escultura profesional exacta.
- Cuello: se ha elevado el pivote de la cabeza y se ha reconstruido una superficie que une el cuello de la camiseta con la base del cráneo, acompañando la inclinación. Se ha ajustado la altura de cámara en primera persona. Persiste una transición visual perceptible de materiales en la mandíbula.
- Manos: nuevo agarre de teléfono, malla continua de 15.406 vértices, dedos de longitudes y grosores diferenciados. Malla continua adicional de 17.630 vértices para reposo/escritorio; morfología localizada del índice para el clic (13 muestras interpoladas, desplazamiento máximo 0,012 unidades de escena). No es un esqueleto completo de manos. Se mantienen los movimientos corporales existentes.
- Actualización de caché v10 y referencias de scripts; HTML autónomo recompilado. No se cambió la lógica del juego.

## Pruebas ejecutadas
- core.test.js: 4 pruebas, ocho preguntas y 8 intervalos exactos de 20 segundos.
- character_asset.test.js: identidad de bytes GLB incrustados, dos morfos de parpadeo y geometría finita.
- motion.test.js: 1.452 muestras de coordenadas, continuidad de raíz, cadera y silla. No certifica ausencia de colisiones.
- grip.test.js: 121 muestras, 3.728.252 vértices, cero penetraciones detectadas en la caja conservadora del teléfono; margen mínimo calculado 0,00450 unidades.
- surface.test.js (ejecutado tras el último ajuste): 372 poses, 11.904 mallas dinámicas, 7.962.208 comprobaciones triángulo/caja, cero intersecciones registradas con la carcasa principal en las superficies comprobadas. No cubre todas las partes del teléfono ni todas las colisiones de la escena.
- anatomy.test.js: 372 poses, dos manos continuas y cuello con coordenadas finitas; morfo de índice localizado (1.567 vértices modificados).
- browser_test.py: pasó el recorrido 2D, selector, controles, 10 impactos, checkpoint temporal, 8 jefes, 160 s, final, emulación móvil y configuración. Ejecutado antes de los últimos cambios exclusivamente visuales de cuello y mano.
- no_save_memory_test.py: tres documentos nuevos, intro activa, sin persistencia de partida; ejecutado antes de los últimos cambios exclusivamente visuales.
- Verificación byte a byte contra el ZIP base: core.js, game.js, art.js, nightmares.js, intro.js, conversation.js, style.css, audio.js y questions.json idénticos.
- build.py: HTML autónomo generado, texturas obligatorias verificadas.
- anatomy_probe.py: capturó los tres primeros planos con renderizador de registro antes de agotar tiempo; no completó la sesión. anatomy_native_probe.js reconstruyó las mallas del personaje en los once planos usando las mismas instantáneas de la habitación y texturas capturadas; los planos de primera persona utilizan una aproximación del ajuste de cámara. render_egl.py: ambos shaders compilados y enlazados, once imágenes OpenGL ES 3.2 renderizadas sin errores GL. No son capturas de una sesión WebGL real.
- WebGL2 en Chromium: creación de contexto fallida también con SwiftShader. No verificada la reproducción WebGL completa ni el rendimiento real. No se ha certificado ausencia de clipping en todas las animaciones (silla, ropa y periféricos incluidos).

## Uso
Abrir Nuestra-historia.html en un navegador compatible con WebGL 2, o desplegar el contenido del directorio en GitHub Pages. Tras actualizar, recargar con Ctrl+F5. Se conservan 10 vidas, 8 jefes, intervalos de 20 segundos y comienzo desde cero. El ZIP contiene los recursos del juego y las capturas; las voluminosas instantáneas JSON de renderizado se omiten, pueden regenerarse mediante tests/scene_probe.py. El script de reconstrucción nativa requiere instantáneas previas. Los modelos y texturas derivados de fotografías contienen datos visuales personales: no publicar el proyecto sin tener en cuenta esta circunstancia.

Estado: mejora experimental parcial. No se considera cumplido el parecido exacto ni el rigging profesional; las manos son estilizadas, no hiperrealistas, y el cuello/rostro aún tienen margen de refinamiento.
