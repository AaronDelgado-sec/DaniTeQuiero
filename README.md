# Edición experimental con referencias fotográficas

Consulta [ESTUDIO-FOTOGRAFICO.md](ESTUDIO-FOTOGRAFICO.md) para los cambios, pruebas y límites de esta edición. Este informe prevalece sobre los informes históricos. Las texturas derivadas de las fotos reales pueden permitir reconocer a la persona: mantener el proyecto privado.

# Actualización: estudio 3D integrado (parcial)

Consultar [ESTUDIO-3D.md](ESTUDIO-3D.md) para el estado, los recursos, las pruebas y las limitaciones. Se conserva el juego 2D original.

---

# Nuestra historia — Avance 3D y Pesadillas

## Ejecutar
Abre `Nuestra-historia.html` en Chrome o Edge con WebGL 2 habilitado. Pulsa el botón para comenzar la historia. Si no se puede inicializar WebGL, utiliza Omitir para acceder al juego 2D. Para repetir la introducción: Configuración → Volver a ver nuestra historia. Si el navegador no permite abrir archivos locales, ejecuta `python -m http.server 8000` desde esta carpeta y abre http://localhost:8000. No hay dependencias externas de ejecución ni APIs.

La introducción vuelve a usar geometría 3D real, con superficies articuladas continuas de brazos, pantalones y dedos. El modelo es una reconstrucción procedural, no un personaje profesional con rig esquelético y skinning. El juego posterior conserva el motor 2D, diez vidas y ocho jefes de la edición Pixel y Pesadillas. Las preguntas y sus respuestas se conservan sin cambios.

Controles: Espacio/↑ saltar, doble pulsación doble salto, ambos SHIFT para agacharse, ESC pausa, A/B/C para responder. El chat dura aproximadamente 50 s en reproducción normal; ×1,5 y ×2 lo aceleran. Mantiene pausa, lectura manual y Salir.

## Inicio siempre desde cero
Cada apertura o recarga comienza en la introducción. No hay guardado de progreso ni de introducción vista; los checkpoints funcionan solo mientras la página está abierta. La configuración privada de respuestas se conserva independientemente. La versión web actualiza su caché; tras publicar, abre con conexión y recarga para recibir los archivos nuevos.

## Código
- `src/webgl3d.js`: renderer WebGL 2, mallas y superficies deformables de articulaciones.
- `src/scene3d.js`: dormitorio, trayectoria, poses, anclajes y personaje.
- `src/intro.js`: línea temporal y velocidad de la conversación.
- `src/core.js`, `src/game.js`, `src/art.js`, `src/nightmares.js`, `src/audio.js`: juego 2D preservado.
- `questions.json`: preguntas y opciones confirmadas.
- `modelos/dormitorio-personaje-pose.glb`: instantánea editable de la escena, sin esqueleto GLB ni animaciones embebidas. No se usa en runtime; las mallas se generan en JS.
- `capturas/3d-*.png`: planos de las mallas y shaders renderizados con OpenGL ES nativo, no capturas del navegador WebGL.
- `python build.py`: vuelve a empaquetar el HTML autónomo.

## Privacidad
Los recuerdos, avatares, capturas y claves del cuestionario se incluyen localmente y pueden inspeccionarse en el código. Comparte en privado; no publiques la conversación en un alojamiento público sin consentimiento.

## Validación
Consulta PRUEBAS.md. Esta es una entrega parcial: la calidad del rostro, el cabello, las manos y las animaciones no cumple todavía la fidelidad profesional exigida. No está certificada la ausencia global de clipping, el rigging completo ni la reproducción en WebGL 2 real del navegador.

### Actualización del selector
El intervalo de jefes se configura en `src/core.js` con `BOSS_INTERVAL = 20`. Después de editar el código, ejecutar `python build.py` para regenerar `Nuestra-historia.html`. Mantener la carpeta `.git` local al reemplazar los archivos y recargar la web con Ctrl+F5 tras publicar.

### Edición de forma craneofacial
La modificación exclusiva de cabeza se documenta en `MEJORAS-CABEZA.md`. El GLB activo y su versión embebida están sincronizados. La deformación se reproduce sobre el GLB original de la edición Agarre con `refine_head_shape.py`; no aplicar de nuevo al GLB actual. El dormitorio GLB de pose sigue siendo una instantánea histórica.
