# Detector de alarmas por patrón: prototipos y medidas

Scripts con los que se eligieron las reglas de `smartwatch_project/main/alarm_pattern.c` (2026-12-24).
Son de un solo uso y se ejecutan desde `audio-lab/data`, con numpy y soundfile.

| Archivo | Para qué |
|---|---|
| `../record_audio.py` | Graba en un WAV el sonido seguido del reloj (firmware con `AUDIO_DIAG_CONTINUOUS` en 1) |
| `espectro.py` | Dibuja el espectro de una grabación en un PNG: `espectro.py audio.wav salida.png inicio fin filas` |
| `pit.py`, `eval2.py`, `eval3.py` | Prototipo en Python y comparación de márgenes. Reciben la carpeta de los scripts |
| `raw.py`, `sim.c` | Pasan las grabaciones por el código C real del reloj |

    python ../tools/alarm_pattern/raw.py <carpeta con un subdirectorio raw>
    gcc -O2 -I<main> -o sim sim.c <main>/alarm_pattern.c <main>/tone_spectrum.c -lm
    ./sim <carpeta>/raw/*.raw

## Resultado con los valores elegidos
Grabación `continuo-alarmas-01.wav` (5.2 min, micrófono del reloj, audio de YouTube solo para medir, no se entrena):

| Segundos | Sonido | Avisa |
|---|---|---|
| 27-62 | tono de 3400 Hz sin pausas | sí |
| 64-114 | grupos de 3 pitidos, 3440 Hz | sí |
| 120-174 | grupos de 3 pitidos, 3150 Hz | sí, con huecos |
| 186-228 | pitidos rápidos y débiles, 1840 Hz, dos tandas | solo la primera |
| 234-243 | microondas, 2060 Hz | sí |
| 261-264 y 282-284 | dos pitidos de 1870 y 1970 Hz | no: hacen falta 4 |
| 298-310 | microondas, 3470 Hz, 17 pitidos | sí |

Avisos equivocados: 5 en unas 2 horas de música, voz, ruidos, llanto y sirenas (audio original, no grabado con el reloj).
Los valores se ajustaron con esa misma grabación. El usuario lo aprobó después en el reloj.
