# Plan Runner

Plan de entrenamiento de carrera y fuerza que se adapta a lo que registras. Funciona sin conexión y se instala como app desde el navegador (Chrome/Edge: botón "Instalar"; iPhone: Compartir → "Agregar a pantalla de inicio").

Los datos se guardan solo en el navegador del teléfono. Usa "Exportar respaldo" en Perfil para tener una copia.

## Publicar una versión nueva

1. `python tools/build.py <plan-runner.html>` regenera `index.html` y los iconos.
2. Sube `VERSION` en `sw.js` para que los teléfonos instalados reciban la actualización.
3. Commit y push a `main`; GitHub Pages publica solo.
