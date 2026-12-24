# Scripts del experimento 5

Scripts de un solo uso, guardados tal como se corrieron en diciembre de 2026. Sirven de punto de partida
para la siguiente ronda: **tienen escritos los nombres de las sesiones y archivos de ese experimento** y no
estan pulidos como las herramientas de `../`. Necesitan los datos locales de `audio-lab/data` (no van a git).

Se corren desde `audio-lab/data`. Los que usan `numpy` o `soundfile` necesitan el entorno `data/.venv`.

| Script | Para que sirvio |
|---|---|
| `alinear.py` | Funciones comunes: leer un log del reloj y ubicarlo en el tiempo dentro del audio de referencia |
| `bloques.py`, `alarmas.py` | Alertas por bloque de la sesion de referencia y por tramo de alarma |
| `propio.py` | Avisos propios de cada tramo y falsas alertas segun el umbral de bebe |
| `umbrales.py`, `umbrales2.py`, `umbrales3.py`, `guarda.py` | Elegir el umbral por clase y el minimo de la segunda muestra |
| `buscar_repetidos.py`, `ubicar_repetidos.py`, `comun_audio.py`, `plan_limpieza.py` | Encontrar audio repetido entre entrenamiento, prueba y referencia |
| `descargar_exp5.py`, `elegir_compil.py`, `preparar_exp5.py`, `aplicar_exp5.py` | Descargar lo aprobado de FSD50K y armar el conjunto de datos |
| `ubicar.py`, `vibracion.py` | Ubicar ventanas grabadas en el audio reproducido y marcar las que tienen el motor vibrando |

`bloques.py`, `alarmas.py`, `propio.py`, `umbrales2.py` y `umbrales3.py` reciben como primer argumento la carpeta de estos
scripts: `python ../tools/exp5/bloques.py ../tools/exp5`.
