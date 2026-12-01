# Edición volumen y anatomía (experimental)
Base: DaniTeQuiero-Anatomia-proyecto.zip, preservado. Las cuatro fotografías del usuario se usaron como referencias visuales; el perfil exterior se trazó manualmente desde la foto lateral y la textura conserva detalles de la foto frontal. No se incluyen las nuevas fotos originales completas.

## Cambios realizados
- Nueva envolvente craneofacial con profundidad guiada por la silueta de perfil, más relieve localizado de nariz, órbitas, pómulos, labios y mandíbula. Se suavizó el relieve para evitar bandas horizontales detectadas al renderizar. Fade capilar y forma de orejas ajustados. No constituye un escaneo 3D ni una réplica exacta.
- Cuello: nueva trayectoria cervical entre el cuello de camiseta y la base del cráneo, posición de cabeza y cámara ajustadas. Se conserva el estilo estilizado; la unión aún puede mejorarse.
- Manos: ambas mallas regeneradas (agarre 15.826 vértices, escritorio 17.648); cuatro dedos de longitudes diferenciadas más pulgar, palma y transición de muñeca. Se añadió una prolongación de la muñeca, se ajustaron radios y puntos finales de los antebrazos y se usan marcos transportados y normales de superficie en la piel. No hay un rig de cinco dedos independiente; todavía se perciben costuras y rigidez en algunos planos.
- Se conserva el sistema de animación anterior. Se actualizó caché v11, HTML autónomo recompilado y recursos GLB sincronizados. La antigua instantánea dormitorio-personaje-pose.glb es histórica y no es el modelo activo.

## Verificación
- Comparación byte a byte: core.js, game.js, art.js, nightmares.js, intro.js, conversation.js, style.css, audio.js y questions.json idénticos al ZIP base.
- core.test.js: 4 pruebas superadas (8 preguntas y claves, intervalos de 20 s, estados excluidos).
- motion.test.js: 1.452 muestras de coordenadas, continuidad y alturas nominales; no equivale a certificar toda la animación.
- character_asset.test.js: GLB coincide con recurso de ejecución, índices válidos, morfos de parpadeo.
- anatomy.test.js: 372 poses, dos manos continuas, geometría finita, morfo del índice localizado.
- grip.test.js: 121 muestras, 3.829.892 vértices y cero penetraciones en la caja conservadora del teléfono; margen mínimo calculado 0,00562 unidades.
- surface.test.js final: 372 poses, 11.904 mallas dinámicas, 8.307.712 comprobaciones triángulo/caja, cero intersecciones registradas con la carcasa principal en las superficies comprobadas. No cubre todos los contactos ni todas las colisiones.
- OpenGL ES nativo: se renderizaron 16 planos/estudios en la iteración anterior a los últimos ajustes localizados del pelo, orejas y nariz; en la última iteración se volvieron a renderizar los primeros 11 estudios/planos antes del límite de ejecución. Las imágenes de dormitorio y detalle facial incluidas son de la última iteración. El resto de capturas de la cinemática pueden corresponder a la inmediatamente anterior. No son capturas de una sesión WebGL en navegador.
- Las pruebas de navegador completas de esta edición no finalizaron dentro del tiempo disponible. No se certifica ausencia de bugs ni reproducción completa de la introducción.
- build.py: HTML generado y recursos obligatorios comprobados.

## Uso y límites
Abrir Nuestra-historia.html en un navegador compatible con WebGL 2, o desplegar el proyecto web (index.html, src, assets, sw.js y questions.json). Actualizar con Ctrl+F5. Se mantienen 10 vidas, 8 jefes, 20 s y ausencia de guardado por identidad del código. No se ha modificado el proyecto base. No se publican las fotos completas, pero las texturas derivadas contienen rasgos personales: mantener la distribución privada. No se considera cumplido el parecido exacto, el rigging profesional ni la ausencia total de clipping. Los scripts de renderizado de diagnóstico requieren instantáneas de escena, omitidas del ZIP por tamaño.
