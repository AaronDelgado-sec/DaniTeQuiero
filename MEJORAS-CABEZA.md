# Forma craneofacial — modificación exclusiva de la cabeza (avance)

Base: `DaniTeQuiero-Agarre-proyecto.zip`. Se conserva íntegro el archivo original.

## Cambios reales

- La malla de cabeza existente se ha deformado mediante un campo tridimensional local. El contorno frontal y el perfil lateral se han estimado manualmente a partir de las fotos; la vista de tres cuartos se ha usado para la revisión artística. No es fotogrametría calibrada ni un escaneo facial.
- Se han corregido anchura de sienes y mejillas, curvatura de la parte superior, relieve frontal, proyección de pómulos, base posterior y contorno mandibular. La altura de la malla de piel (sin cabello ni orejas) baja un 2,44 %, su anchura máxima cambia −0,20 % y su profundidad total aumenta 1,75 %, medidas en unidades relativas al modelo. No se han inferido centímetros reales.
- Se han conservado los mismos índices, UV, pesos, materiales y texturas de la cabeza. Las superficies de pelo, ojos y orejas se adaptan al campo de deformación. Los dos morfos de parpadeo se recalculan a partir de las posiciones deformadas. Se recalculan las normales y se suavizan las costuras de UV; se unifican las posiciones de los polos de la superficie craneal.
- El pivote, las transformaciones y el cuello no se modifican. `src/scene3d.js`, `src/webgl3d.js`, las mallas de manos y ropa, el código del juego 2D y las texturas originales conservan sus bytes.
- El GLB activo (`modelos/personaje-cabeza-estudio.glb`) coincide exactamente con los bytes embebidos en `src/character-head.js`. Se ha actualizado la versión de caché a `nuestra-historia-cranio-v13` y recompilado el HTML. La instantánea histórica del dormitorio GLB no es el modelo activo.
- Para reproducir la deformación desde el GLB anterior: `python refine_head_shape.py ruta/al/GLB/anterior` (requiere NumPy y SciPy). Ejecutar después `python build.py`. No ejecutar la deformación sobre el modelo ya deformado. El generador histórico `build_character_head.py` conserva el procedimiento de la versión anterior.

## Verificación realizada

- `tests/character_asset.test.js`: carga de GLB, coherencia entre el recurso activo y el archivo editable, índices válidos, dos morfos de parpadeo en cinco pesos. La cabeza tiene el rig previo de una articulación, no un rig facial completo.
- Comparación binaria de seis mallas: índices, UV, pesos, materiales y texturas embebidas idénticos; posiciones y normales finitas; rig y clips preservados. La topología procede del modelo anterior.
- `tests/core.test.js`: 4 pruebas, ocho preguntas y ocho intervalos de 20 segundos.
- `tests/motion.test.js`: 1.452 muestras nominales de trayectoria y continuidad.
- `tests/anatomy.test.js`: 372 poses con cuello y dos manos presentes y coordenadas finitas; no certifica todas las colisiones.
- `tests/browser_test.py`: recorrido 2D completo en Chromium con ambos personajes (emulación móvil para ella), diez impactos, ocho jefes, 160 segundos activos, SHIFT, salto doble, pausa, respuestas y escena final.
- `tests/no_save_memory_test.py`: tres documentos nuevos, datos anteriores ignorados/eliminados y ausencia de guardado de progreso tras jugar y simular salida. `tests/no_save_test.py` (HTTP local real) quedó bloqueado por ERR_BLOCKED_BY_ADMINISTRATOR.
- La prueba de conversación y transición con un renderizador de registro pasó en una iteración previa de esta deformación (49,8 s simulados de chat). En la versión final se reemplazaron las mallas de cabeza de esas mismas instantáneas usando el recurso de ejecución final y el mismo cálculo de parpadeo; se renderizaron los once planos. No se modificó el código de la secuencia ni las transformaciones.
- OpenGL ES 3.2 nativo: renderizados finales de ocho perspectivas con y sin texturas, once planos del juego y comparación de dormitorio, sin errores GL. Chromium no proporcionó un contexto WebGL 2 ni con SwiftShader; no se certifica el renderizado continuo en navegador.
- Comparación SHA-256 de archivos originales: los cambios de ejecución se limitan a `src/character-head.js`, el GLB de cabeza, `index.html`, `sw.js` y HTML recompilado. Las capturas son evidencias regeneradas. El archivo `evidencias/cabeza/identidad.txt` recoge la comprobación realizada antes de actualizar las últimas capturas de cabeza.

## Limitaciones

El parecido y la forma han mejorado parcialmente, pero las comparativas todavía muestran diferencias en la frente, el relieve facial, la forma de las orejas y la transición inferior de mandíbula y nuca. La cara conserva parte de la apariencia de la malla anterior. No se ha sustituido por una cabeza profesional esculpida desde cero, no se ha calibrado la perspectiva fotográfica y la parte posterior no se observa directamente en las tres fotos. No es una réplica anatómica exacta ni se puede afirmar ausencia total de bugs. Las fotos reales nuevas no se incluyen en el ZIP; la comparación que las contiene se entrega por separado. Las texturas de versiones anteriores pueden contener rasgos fotográficos personales: conservar el proyecto privado si procede.
