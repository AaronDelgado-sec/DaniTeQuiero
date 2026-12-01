# Resultados actuales del estudio 3D

Consultar [ESTUDIO-3D.md](ESTUDIO-3D.md) y `evidencias/estudio-3d/` para las pruebas de esta entrega parcial.

---

## Historial de pruebas de la versión base (no corresponde a los nuevos modelos)

# Informe de implementación y verificación

Base: última versión Pixel y Pesadillas; se recuperó la escena tridimensional de Continuidad como base para las mejoras. Los archivos questions.json, core.js, game.js, art.js, nightmares.js, audio.js, conversation.js y style.css se compararon byte a byte con la última versión: idénticos. No se han rediseñado por segunda vez los jefes existentes, que ya son ocho diseños distintos.

| Comprobación | Resultado |
|---|---|
| `node tests/core.test.js` | 4 pruebas superadas: opciones, claves, intervalos y estados excluidos |
| `node tests/motion.test.js` | 1452 muestras y 11 límites de estado: raíz, orientación, altura, silla y contacto nominal |
| `node tests/grip.test.js` | 121 poses, 943074 vértices de las manos; ninguna penetración del volumen principal del móvil detectada |
| `node tests/surface.test.js` | 372 poses, 4232 mallas dinámicas válidas, 2190144 comparaciones triángulo/caja. Detectó intersección del antebrazo en guardado; corregida y repetida sin incidencias en esas muestras |
| `python tests/browser_test.py` | Chromium: 10 impactos, checkpoint, 8 jefes, 320 s, final, doble salto y SHIFT. Emulación móvil, configuración y exportación personalizada |
| `python tests/chat_speed_test.py` | Cambio de velocidades, pausa, 23 entradas en orden; Salir y transferencia al menú con carrera en cero. Renderizador de registro |
| `python tests/scene_probe.py` | Una ejecución completó la línea temporal, 49,7 s medidos de chat simulado en el tramo del test. La última repetición agotó su tiempo después de medir chat; una prueba separada posterior verificó Salir y MENU |
| `python tests/render_egl.py` | 11 planos finales mediante OpenGL ES 3.2 Mesa/llvmpipe; shaders compilados y enlazados, sin errores GL reportados |
| `python tests/export_glb.py` | GLB de una pose reabierto: 116 mallas únicas y 412 instancias |
| WebGL 2 real en Chromium | Bloqueado: los contextos devolvieron null con ANGLE/SwiftShader y EGL, incluso con sandbox GPU desactivado |

## Límites
- El modelo sigue siendo procedural. El rostro tiene geometría volumétrica y texturas faciales dibujadas; las articulaciones se representan mediante superficies barridas de topología estable y no mediante un rig de producción con pesos de vértices. La comparación artística muestra diferencias significativas con la referencia, especialmente la cara, cabello y manos. El GLB no es un personaje riggeado.
- El test de superficie emplea una caja conservadora para el cuerpo principal del móvil, reducida 0,2 mm para excluir contactos fronterizos; no cubre el módulo de cámaras, ropa, silla, todos los objetos ni el movimiento continuo entre muestras. La prueba de movimiento verifica coordenadas y continuidad nominal, no todas las colisiones físicas. No certifica ausencia total de clipping ni animaciones realistas.
- Los ocho jefes de la edición anterior se conservan con sus diseños procedurales y efectos. La progresión del miedo es una intención artística, no una medición objetiva.
- No se ha comprobado el rendimiento de 60 FPS en hardware físico ni la secuencia completa con WebGL real. Las pruebas de navegador del juego 2D se ejecutan cargando el HTML en memoria, con almacenamiento simulado y tiempo de juego acelerado. No verifican file://, persistencia real del navegador o compatibilidad física móvil.
- El dormitorio contiene zonas reconstruidas a partir de una sola vista; no es una reproducción exacta de lo no visible. La animación de guardar el teléfono y la interacción con la silla todavía requieren revisión de animación profesional.

No se considera cumplido el prompt maestro al 100 %. Se entrega una base funcional para continuar la mejora sin perder la jugabilidad.

## Corrección sin guardado — 1 de diciembre de 2026
- Se eliminan las escrituras y lecturas del progreso y del indicador de introducción vista, además del botón de continuar partida. Se conservan las respuestas configuradas y los checkpoints en memoria.
- `node --check` de game.js, intro.js y sw.js: superado. `node --test tests/core.test.js`: 4 comprobaciones internas superadas (preguntas, validación, temporización y estados).
- `tests/no_save_memory_test.py`: superado en Chromium con localStorage simulado y rutinas de dibujo desactivadas por restricciones del entorno. Tres documentos nuevos, eliminación de guardados antiguos, introducción activa, ausencia de botón de reanudación, ausencia de guardados durante la partida y pagehide, conservación de una clave ajena.
- `tests/no_save_test.py`: bloqueado por política de navegación del navegador al servidor HTTP local (ERR_BLOCKED_BY_ADMINISTRATOR). Prueba real de recarga, cierre y reapertura de ambos puntos de entrada y Service Worker en el navegador del usuario pendiente. La antigua prueba completa de navegador también quedó bloqueada por problemas de renderizado y tiempo de ejecución. No se ha revalidado la cinemática 3D.
- Caché web actualizada a v6, URLs de scripts modificados versionadas y petición de red sin caché HTTP. La versión autónoma se regeneró desde el código fuente actualizado.

## Corrección del selector y temporizador de 20 segundos

Causa: durante la retirada de la persistencia se habían eliminado accidentalmente dos llamadas Canvas `save()`, dejando `ctx.ctx.translate` y `c.c.globalAlpha`. Se restauran las llamadas de estado gráfico, que no escriben datos persistentes. Se sincronizan HUD, instrucciones, aviso, generación de obstáculos y estadísticas con `Core.BOSS_INTERVAL = 20`. Se actualizan las versiones de scripts y la caché del Service Worker.

Pruebas ejecutadas: `node tests/core.test.js` (4/4); `python tests/browser_test.py` (Chromium, HTML cargado en memoria, retratos con píxeles visibles, selección de ambos personajes, diez impactos y recuperación, pausa, ocho jefes, 160 s de carrera, final, controles móviles emulados y exportación personalizada); `python tests/no_save_memory_test.py` (tres documentos nuevos, almacenamiento antiguo simulado, introducción activa y ausencia de persistencia de progreso, sin sustituir el renderizador 2D). Todas superadas. `python tests/no_save_test.py` bloqueada por ERR_BLOCKED_BY_ADMINISTRATOR al navegar a HTTP local. No se verificó la reproducción gráfica WebGL de toda la introducción ni el despliegue real en GitHub Pages.
