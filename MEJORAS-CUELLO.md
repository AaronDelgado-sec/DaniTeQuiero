# Reconstrucción cervical exclusiva — avance

Base: `DaniTeQuiero-Craneo-proyecto.zip`. El original se conserva intacto.

## Cambios realizados

- Se sustituyó la superficie cervical anterior (barrido elíptico con tapas redondeadas) por una malla dinámica de 64 sectores y 32 divisiones longitudinales. La forma superior se ancla mediante 64 muestras de intersección vertical con la superficie inferior de la cabeza existente, calculadas sobre el GLB activo. El borde inferior se ancla a la transformación de la camiseta, sin cambiarla. El perfil frontal, los laterales y la nuca tienen controles distintos; se utiliza una interpolación cúbica entre ambos marcos de referencia. Se añadieron tapas internas y normales calculadas por derivadas de la superficie.
- Se ajustó el volumen bajo la mandíbula y eliminó el saliente posterior anguloso del modelo previo. El tono se tomó de muestras de la textura de piel próxima al anclaje superior (#c59474). Los perfiles reales se usaron como referencia visual, no como escaneo calibrado. No se estimaron centímetros ni medidas físicas exactas.
- Solo cambia el objeto `neckSkin` en `src/scene3d.js`. No se modifica la cabeza, los pivotes, el cuerpo, la ropa, los brazos, las manos, el móvil, la cámara, la iluminación global ni la lógica de la cinemática.
- Se actualiza la versión del script de escena en index.html y sw.js y el nombre de caché. Se ejecuta build.py para regenerar el HTML autónomo y verificar todas las imágenes obligatorias, incluido character-eye.jpg.
- `modelos/cuello-anatomico-pose-cama.glb` es una instantánea editable de la geometría dinámica (2.147 vértices, 4.224 triángulos), en coordenadas del personaje. No es un recurso independiente utilizado por el motor ni un rig profesional: el cuello se reconstruye por pose en scene3d.js.

## Pruebas ejecutadas

- core: 4 pruebas, ocho intervalos exactos de 20 segundos.
- motion: 1.452 muestras nominales de trayectoria y continuidad.
- anatomy: 372 poses, cuello y manos con coordenadas finitas e índices válidos.
- neck_isolation: en 372 poses se compararon todos los objetos del personaje excepto neckSkin contra la escena original; sus geometrías, materiales y transformaciones resultaron idénticos. Triángulos del cuello no degenerados y normales de longitud unitaria. No es una comprobación exhaustiva de intersecciones.
- character_asset: los GLB existentes siguen coincidiendo con sus recursos embebidos; morfos y recursos válidos.
- surface: comprobaciones de superficies y colisiones con el teléfono, sin fallos (15.960.528 comprobaciones de triángulos según el registro). No certifica colisiones del cuello.
- browser: juego 2D completo en Chromium, ambos personajes (ella en emulación móvil), diez vidas, ocho preguntas, recuperación temporal, SHIFT, pausa y escena final.
- no_save_memory: tres aperturas de documento, sin reanudación ni persistencia del progreso.
- chat: 23 mensajes en orden, pausa, cambios de velocidad, salida y MENU con un renderizador de prueba sin WebGL.
- OpenGL ES 3.2 nativo: 41 imágenes renderizadas sin errores GL; 11 planos del dormitorio y 30 vistas aisladas (comparativas y variantes arcilla). Para estas imágenes se reutilizaron los registros de escena de la edición craneal y se sustituyó exclusivamente el objeto cervical con el generado por el código actualizado. Se conserva cámara y resto de objetos. No son imágenes conceptuales.
- Se reabrió correctamente el GLB de la pose de cama.
- El test independiente grip.test.js no terminó dentro del tiempo de ejecución disponible; el test surface sí terminó. Chromium devuelve false al solicitar WebGL2, incluso con SwiftShader; no se certifica la reproducción 3D continua en navegador.

## Limitaciones

El contorno de la nuca y la transición bajo la barbilla mejoran claramente frente al saliente anguloso anterior. Aún se aprecia una diferencia de sombreado bajo la mandíbula y el cuello no es una reconstrucción exacta de la persona: las fotografías no contienen una escala ni una vista posterior completa. La malla conserva el carácter estilizado y se deforma por interpolación de puntos, no por un rig cervical muscular profesional. No se ejecutó una detección exhaustiva de penetraciones del cuello con todas las mallas ni se garantiza ausencia de fallos en toda la animación. Las vistas aisladas no incluyen cadena ni mobiliario; los planos del dormitorio sí conservan los objetos originales. Se entrega como mejora parcial comprobable, no como validación artística definitiva.

Las fotografías nuevas no se incluyen en el ZIP; la comparación con fotos se entrega por separado. El proyecto conserva texturas personales de ediciones anteriores.
