# Edición de agarre y antebrazos — avance
Base: DaniTeQuiero-Volumen-proyecto.zip. Se conserva el modelo facial y el juego 2D. No es una reconstrucción anatómica profesional definitiva.

## Cambios
- El agarre de cada mano y el antebrazo es una sola superficie cerrada de 32.708 vértices, con cuatro dedos y pulgar, palma, muñeca y perfil de antebrazo suavizado. El recurso GLB coincide con el binario que usa el motor.
- Se ha reducido el teléfono al 78 % de sus dimensiones anteriores y reajustado su inclinación y altura. El acercamiento de cámara se adapta al nuevo tamaño.
- El codo se alinea con la dirección de la muñeca en la pose de agarre. Durante la retirada del móvil se deforma únicamente el tramo proximal de la malla, se separan lateralmente las manos y se limita la dirección de flexión para evitar volver hacia la carcasa. La prueba detectó intersecciones en dos iteraciones, corregidas antes del empaquetado.
- Se mantienen las manos independientes del escritorio y sus morfos existentes; no hay un esqueleto por dedo. La postura de guardar el teléfono y otras colisiones con muebles o ropa no han sido certificadas integralmente. El resultado visual aún es estilizado, con rigidez de dedos y posibles deformaciones; no equivale a una mano humana escaneada.
- Caché v12, referencias JS actualizadas y HTML autónomo recompilado.

## Pruebas ejecutadas
- core.test.js: 4 pruebas superadas, ocho intervalos de 20 segundos y respuestas conservadas.
- character_asset.test.js: GLB coincide con recurso de ejecución, índices y geometría válidos.
- motion.test.js: 1.452 muestras nominales de trayectoria y continuidad.
- anatomy.test.js: 372 poses con geometría finita; morfo de clic conservado.
- grip.test.js: 121 muestras, 7.915.336 vértices comprobados, margen mínimo 0,0016326 en coordenadas locales del teléfono, sin penetraciones detectadas.
- surface.test.js: 372 poses, 11.660 mallas dinámicas, 15.960.528 triángulos comprobados contra la caja conservadora de la carcasa principal, sin intersecciones detectadas. Se corrigió la transformación inversa por el escalado del móvil; rechazo AABB previo al SAT sin reducir cobertura. No cubre todas las superficies del teléfono, auto-intersecciones, contactos físicos ni colisiones de otros objetos.
- OpenGL ES 3.2 nativo: 11 planos renderizados y un detalle posterior adicional, sin errores GL; no es una reproducción WebGL completa en navegador.
- Chromium: recorrido completo de lógica 2D, selector de ambos personajes, diez impactos, recuperación, ocho jefes, 160 segundos activos, salto, pausa, SHIFT, controles táctiles emulados y final. Las tres aperturas de la prueba sin guardado también superadas. Se utilizaron documentos nuevos con almacenamiento simulado para la prueba de persistencia.
- Identidad byte a byte de 11 archivos protegidos: core, game, art, nightmares, intro, conversation, style, audio, questions, character-head y character-clothes.
- La cinemática WebGL completa en tiempo real no se ha verificado. El agarre utiliza una pose esculpida y deformación del antebrazo, no animación esquelética profesional de cada dedo.

## Uso
Abrir Nuestra-historia.html o desplegar el proyecto web (index.html, src, assets, sw.js y questions.json). Actualizar con Ctrl+F5. Las instantáneas JSON de render no se incluyen por tamaño. El ZIP de origen permanece intacto. No publicar las texturas fotográficas ni los recuerdos personales sin considerar su privacidad.
