# Edición de continuidad — informe de pruebas y limitaciones

## Cambios realizados
- Nueva referencia de postura: pelvis más próxima al borde de la cama, torso inclinado, cabeza inclinada, manos y móvil orientados hacia los ojos. Se han ajustado proporciones de cabeza, piernas, camiseta y zapatillas. Se conserva el modelo procedural de base: no es una reconstrucción artística exacta.
- Móvil con geometría y textura de la versión refinada, nuevo encuadre y orientación; la pose del agarre queda congelada durante el tránsito de entrada y salida del chat. Se corrige el plano oscuro por cámara situada dentro del torso. Nueva etapa de guardado del móvil con bloqueo de pantalla y desplazamiento hacia el bolsillo. La oclusión del bolsillo y la liberación de manos son aproximaciones; no existe una simulación completa de tela y bolsillo.
- Pose de cadera, inclinación, pies y orientación controlada mediante una función temporal. Piernas con cálculo de rodilla mediante IK geométrica aproximada; ruta por segmentos y apoyos alternados durante la caminata. No es un rig con skinning profesional.
- Interacción con silla: aproximación, giro para alcanzar la silla, desplazamiento de ésta, giro para sentarse, descenso de pelvis, acercamiento al escritorio y colocación gradual de las manos. Primera persona después del descenso. Las alturas nominales del asiento y pelvis están coordinadas. El contacto de mano con silla y los movimientos de ruedas no tienen simulación física integral.
- Conservación del código 2D (core.js, art.js, audio.js, game.js), preguntas y conversación sin cambios respecto a la versión refinada. Clave de introducción actualizada para reproducirla una vez sin borrar partida.

## Pruebas ejecutadas
| Prueba | Resultado | Alcance |
|---|---|---|
| `node --test tests/core.test.js` | 4 grupos aprobados | Preguntas, claves, distractores, temporizador y exclusión de pausa |
| `node tests/grip.test.js` | 121 poses, 943074 vértices, distancia mínima positiva ~0.00250 | Vértices de manos contra caja conservadora del teléfono en agarre normal; no cubre toda la animación de guardado ni intersecciones entre triángulos |
| `node tests/motion.test.js` | 1452 muestras aprobadas | Coordenadas finitas, altura de pies, continuidad de raíz, cadera, orientación y silla en 11 cambios de estado; contacto nominal pelvis/asiento. Se detectó y corrigió un salto de cadera al acabar la caminata. No es un test de colisiones de mallas. |
| `python tests/scene_probe.py` | Aprobada | Chromium con renderizador de registro: historia de mariposa, 23 mensajes, pausa, salida, llegada a menú y cero tiempo activo. Capturas de mallas en 11 fases exactas. |
| `python tests/render_egl.py` | Aprobada | GLSL ES 3.00 compilado y enlazado; 11 planos con OpenGL ES 3.2 Mesa llvmpipe, sin error GL. Revisión visual de planos; se corrigió el plano oscuro de la cámara del teléfono. |
| `python tests/browser_test.py` | Aprobada | Recorrido 2D: 8 jefes, 320 segundos, checkpoints, selección, salto, controles móviles emulados, final; realizada antes del ajuste final de continuidad de cadera, que sólo afecta a scene3d.js. |
| `python tests/export_glb.py` | Aprobada | GLB de pose estática de dormitorio y personaje reabierto. |
| WebGL 2 real en Chromium | Bloqueada | getContext('webgl2') devolvió null con SwiftShader y EGL; la reproducción gráfica integrada no se ha podido probar. |

## Criterios pendientes
No se considera alcanzada la fidelidad profesional de la referencia ni la ausencia total de clipping. El modelo sigue siendo procedural y las poses son aproximadas. No se verificaron colisiones continuas de todas las mallas, todos los contactos de manos, el bolsillo, el apoyo de pies en cada fotograma ni la compresión de la silla. Los planos revisados no sustituyen una reproducción completa a velocidad real. Tampoco se certificaron los 60 FPS, dispositivos físicos, audio perceptual ni la apertura local file://. GLB estático sin rig de estudio. No se han generado los 23 planos solicitados. El menú sobre el monitor sigue siendo una reconstrucción dinámica de la interfaz. Las imágenes 3D son renderizados nativos de las mallas, no capturas de WebGL en navegador.

No se ha cambiado el contenido privado ni las respuestas. Compartir los archivos únicamente en privado.
