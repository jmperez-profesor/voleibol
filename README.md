# VolleyVision · CV Santa Pola

En [VolleyVision](https://jmperez-profesor.github.io/voleibol/), inicia sesión, activa Tailscale y selecciona el partido de Xàtiva. También puedes vincular el MP4 completo local. Los seis visores del primer set utilizan la grabación original sin recortar. La vista previa de Drive no permite estos saltos.

- **Mapa de ataques** muestra seis acciones, con filtros por banda y ganador del punto. Las flechas son aproximadas.
- **Comparar jugadas** sincroniza dos de nueve acciones en el golpe o la recepción.
- **Mapa de posiciones** muestra la ocupación de Xàtiva en tres instantes de cada fragmento. Las letras son marcadores de imagen.
- **Seguimiento del balón** reproduce siete acciones con marcas corregibles.
- **Revisar balón** admite importar y exportar CSV. Importa tu última revisión local al abrir la versión web por primera vez. Las decisiones del navegador prevalecen al importar.
- **Comparar detectores** contrasta dos modelos en 122 instantes seleccionados por su dificultad. Esa muestra no mide la precisión global.

Exporta las correcciones antes de cerrar. Los datos de navegación, ejemplos tácticos y coordenadas sin identificadores están en el código público. Los vídeos y las exportaciones completas se mantienen fuera del repositorio.

## Detector CPU V3

En una copia local separada, con Python 3.11 y un entorno virtual, instala las dependencias y procesa los 13 segundos anteriores al segundo 519 de la grabación a 30 fps.

```sh
python -m pip install numpy opencv-python-headless
python detector.py partido.mp4 519
```

El resultado se guarda en estimaciones.csv y usa coordenadas de 640 × 360. Mueve el CSV antes de otra ejecución. Para reentrenar, instala scikit-learn y ejecuta `python entrenar.py partido.mp4` en una carpeta nueva con detector.py, balon.npz, entrenar.py y los archivos privados revision.csv y marcas.json. Usa únicamente el partido original de Xàtiva. El entrenamiento reserva los últimos diez fragmentos y escribe candidato.npz. No publiques los archivos locales, las cachés ni las credenciales.
