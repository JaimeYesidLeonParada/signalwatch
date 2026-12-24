---
name: retrain-sound-model
description: Reentrenar el modelo de deteccion de sonidos de SignalWatch (Edge Impulse 1176469). Guia paso a paso, de la linea base y la recoleccion de audio con el reloj hasta exportar el modelo, integrarlo en el firmware y validarlo. Usar cuando se pida reentrenar, mejorar o evaluar el modelo, reducir falsas alarmas o agregar una clase de sonido.
---

# Reentrenar el modelo de sonidos de SignalWatch

El modelo es el corazon del reloj: avisa de ambulancia, bebe llorando y alarma de incendio a una
persona con discapacidad auditiva. **Se trabaja despacio y midiendo.** El usuario es hispanohablante,
trabaja paso a paso, quiere que se le explique en lenguaje sencillo y que se le pregunte antes de
decidir (ver la memoria `user-working-style`). Nunca se hace commit, push ni se sube algo a
Edge Impulse sin que el lo pida.

## 0. Antes de empezar

1. Leer la memoria del proyecto (`model-training-plan`) y estas dos cosas del repo:
   - `audio-lab/docs/etiquetado-de-audio.md`: las 5 clases, casos mezclados, formato, nombres y reglas
     de entrenamiento y prueba. **Son las reglas; no se improvisa otra cosa.**
   - `audio-lab/README.md`: flujo de trabajo y el "contrato" con el firmware.
2. Confirmar en que rama se esta. El trabajo de datos vive en la rama `audio-lab` (carpeta `audio-lab/`).
   Los cambios al firmware (integrar el modelo, `audio_diag`) van en `main` o en una rama de firmware,
   no mezclados con los datos.
3. Preguntar al usuario el objetivo de esta ronda (falsas alarmas, nueva clase, mas sensibilidad...) y
   que tiempo tiene para grabar. Si algo de lo siguiente ya cambio (clases, ventana), actualizar este archivo.

## Estado actual (2026-12-24): leer esto primero

- **Modelo del reloj: experimento 5** (Edge Impulse **1176469**, deploy version 4), en `main`. 5 clases: `ambulance` (cualquier
  sirena de emergencia), `baby-crying`, `fire`, `noise`, `speech`. Conv1D 16/32/64, dropout 0.25, mismo MFCC, aumentacion
  (ruido Low, bandas de tiempo y frecuencia Low, sin warp), 45 ciclos, lr 0.005. En el reloj la red tarda ~390 ms (v7: 61 ms).
- El proyecto 535757 es el modelo anterior (v7, 4 clases). No se toca. La seccion "Datos de partida" describe ese modelo.
- **Umbral por clase** en `alert_catalog.c` (`vibrate_pct`: ambulance 40, baby-crying 70, fire 40). Esta medido para este modelo:
  con otro modelo hay que volver a medirlo (`tools/eval_model/sim_alerts.c`).
- **Linea base para la siguiente ronda** (sesion de referencia real, 37.6 min sin alarmas): 1.01 falsas alertas/min
  (baby 0.45, ambulance 0.43, fire 0.13); v7 daba 9.35. Los objetivos de abajo aun no se cumplen.
- **Lo que falla:** llantos suaves (volumen medio 0 de 9 lecturas), sirenas a volumen bajo, trompetas y notas largas que parecen
  llanto o sirena, y alarmas de incendio que el usuario probo sin exito (sonidos sin identificar).
- **Ideas para el experimento 6:** mas llanto suave, musica con trompetas y notas largas, mas alarmas de incendio grabadas con el reloj.
- **Lecciones:** la validacion no predice el reloj; decidir con la sesion de referencia. Calibrar el volumen antes de cada
  sesion (rms del log parecido al de la linea base) o la comparacion no vale. El limite de 60 min de Edge Impulse no da para
  100 ciclos con ~30000 clips: 45 bastan. Buscar audio repetido entre train, test y referencia antes de subir.
- Historial completo: `audio-lab/data/RESULTADOS.md` y `SESIONES.md`. Scripts de la ronda: `audio-lab/tools/exp5/`.

**Ramas:** `main` lleva el firmware con el modelo aprobado. `audio-lab` lleva todo lo anterior mas los datos y herramientas de
entrenamiento. Un modelo nuevo se integra y se prueba en una rama; al aprobarlo, solo los commits de firmware pasan a `main`, y luego
`main` se une a `audio-lab`.

## Datos de partida (2026-11-12)

- Proyecto Edge Impulse **Baby-Crying-Detection**, id **535757**. Cuenta del usuario (plan gratuito: la
  duracion de los trabajos y los proyectos son limitados). Target mostrado: Espressif ESP-EYE (el reloj
  es un ESP32-C6: la estimacion de tiempos de Edge Impulse no es la real).
- Modelo actual: 4 clases (`ambulance`, `baby-crying`, `fire`, `noise`); MFCC (13 coeficientes, trama y
  paso de 20 ms, 32 filtros, FFT 256, normalizacion 101, pre-enfasis 0.98); ventana **1000 ms**, paso
  500 ms, 16 kHz, zero-pad activado; red 1D-CNN (reshape 13 columnas; conv 8 filtros k3; dropout .25;
  conv 16 filtros k3; dropout .25; flatten); 100 ciclos, learning rate 0.005; **sin data augmentation**;
  int8. Entrada 650 caracteristicas.
- Datos actuales: ~2 h 30, todo de internet: bebe 59 min en clips de 3 s; fuego, ambulancia y noise
  ~20 min en clips de 1 s cortados de grabaciones largas. Validacion 94.8 % (fuego 97 %), **optimista**
  (trozos de una misma grabacion en entrenamiento y validacion). Noise es la clase mas debil (F1 0.87).
- Originales largos: `<carpeta local de la tesis>\Sonidos\`
  (por ejemplo `Alarma-Fuego\fire-N.wav`). **No se borran nunca.**
- Hallazgos que motivan el reentrenamiento:
  - El micro del reloj oye bajo (pico ~2000 de 32768 con altavoz de PC; ganancia PGA 36 dB, maximo 42)
    y distinto a las grabaciones de internet. No satura con altavoz de PC; una alarma real si podria.
  - La alarma P2R (Colombia) es un tono de ~3 kHz en pulsos (3 pitidos y pausa). El modelo la reconoce
    en ~la mitad de las ventanas; por eso `alert_module` usa "las 2 mejores de las ultimas 4 ventanas".
  - Las **voces** (conversacion, videos) disparan baby-crying y ambulance. La musica casi no.

## Linea base (para comparar siempre contra esto)

Sesion de ~48 min de videos por el altavoz del PC y el usuario hablando (log en
`audio-lab/data/musica.log`), medida con `audio-lab/tools/analyze_session.py`:

| Clase | Ventanas con alerta (medio o alto) | Por minuto |
|---|---|---|
| baby-crying | 144 de 909 (15.8 %) | **3.02** |
| ambulance | 15 de 909 (1.7 %) | **0.31** |
| fire | 0 | 0 |

Ademas, funcionan (altavoz de PC, volumen medio): ambulancia, bebe llorando y alarma P2R.
Esta base no es una sesion repetible. **El paso 1 crea la sesion de referencia fija** para poder comparar
de verdad antes y despues.

## 1. Sesion de referencia (hacerla ANTES de cambiar nada)

Objetivo: una prueba identica que se pueda repetir con cada modelo.

1. Armar una lista fija de contenido, guardada como archivos locales (no enlaces que cambien):
   ~20 min de voces (conversacion, entrevistas, TV, ninos hablando) en espanol e ingles, ~10 min de
   musica (rock pesado, rock en espanol, salsa), ~5 min de ruidos (golpes, pitidos de aparatos, risas).
   Guardar en `audio-lab/data/referencia/` y escribir en `referencia/LEEME.md` la lista, el orden, el
   volumen del altavoz, la distancia al reloj y el dispositivo que reproduce.
2. Anadir tambien los sonidos reales para comprobar que se siguen detectando: ambulancia, bebe llorando
   y alarma P2R, cada una a volumen bajo, medio y alto.
3. Con el firmware actual y el volcado apagado, reproducir la lista, guardar el log con
   `capture_serial.py` y medirlo con `analyze_session.py`. Ese numero es la linea base **repetible**.
4. Estos audios de referencia **no se usan para entrenar** (son la prueba).

## 2. Recolectar audio con el reloj

Estado actual del volcado: en `smartwatch_project/main/audio_diag.h`, `AUDIO_DIAG_DUMP` esta en 0 en git.
Para recolectar se pone **en 1 solo en la copia local, sin commit**, y se carga el firmware.
`AUDIO_DIAG_DUMP_ONLY_ALERTS` en 1 guarda solo las ventanas que el modelo clasifica como alerta (sirve
para capturar falsas alarmas). En 0 guarda una ventana cada 4 s de cualquier clase (sirve para recolectar
`speech` y `noise` en general y las clases de alerta reproducidas a proposito).

Procedimiento (Windows, puerto del reloj normalmente **COM17**; COM7 y COM8 son Bluetooth):

1. Cargar el firmware (flash) y **cerrar el monitor de ESP-IDF** (dos programas no pueden usar el puerto).
2. Guardar el puerto serie en un archivo, con el Python de ESP-IDF (el del sistema no tiene `pyserial`):
   ```powershell
   C:\Espressif\tools\python\v6.0\venv\Scripts\python.exe audio-lab\tools\capture_serial.py COM17 audio-lab\data\sesion-XX.log
   ```
   Ctrl+C para parar. El reloj puede reiniciarse al abrir el puerto.
3. Reproducir el contenido de **una sola categoria por sesion** ("sesion pura"). Una sesion = una fuente.
   Anotar en `audio-lab/data/SESIONES.md`: nombre de la fuente, fecha, contenido, clase, volumen,
   distancia, dispositivo, minutos, archivo de log. (Sin esta tabla no hay forma de etiquetar bien.)
4. Que grabar, con la meta de las reglas (aprox. ventanas de 1 s): ambulance, baby-crying y fire ~1.800
   cada una (mitad o mas con el reloj, a volumen bajo, medio y alto, y a distintas distancias; altavoz de
   PC y de celular); speech ~3.600 (hombres, mujeres, ninos, TV, videos, a distintas distancias);
   noise ~3.600 (musica de varios generos, ambiente, golpes, pitidos de electrodomesticos y celular,
   risas, gritos, tos, silencio y ruido de cuarto).
5. Falsas alarmas dificiles: dejar sesiones largas de voces y videos con `ONLY_ALERTS` en 1: capturan
   justo lo que el modelo confunde. Esos clips se etiquetan por el contenido de la sesion.

## 3. Convertir y etiquetar

1. Convertir cada log a WAV:
   ```powershell
   python audio-lab\tools\audiodump_to_wav.py audio-lab\data\sesion-XX.log audio-lab\data\sesion-XX-wav
   ```
   Cada archivo se llama `audiodump-<id>-<lo que el modelo creyo>.wav`. **Ese nombre no es la verdad.**
2. **Escuchar una muestra** (10 a 15 archivos al azar) de cada sesion para confirmar que es pura. Si hay
   mezcla (por ejemplo un video que si traia un llanto o una sirena), se separan a mano o la sesion se
   etiqueta clip por clip.
3. Aplicar las reglas del documento de etiquetado. Lo dudoso (llanto de ninos mayores, sirenas de
   policia y bomberos, alarmas de temblor, mezclas donde la alerta casi no se oye) va a `dudosos`.
4. Los 246 WAV de falsas alarmas ya recolectados estan en `audio-lab/data/salida-musica/` (62 ambulance,
   184 baby-crying por etiqueta del modelo). Fueron una sesion de voces y videos sin llantos ni sirenas
   conocidos: pendiente escuchar una muestra y, si es pura, etiquetarlos `speech` (o `noise` si es
   musica).

## 4. Preparar los clips (`prepare_dataset.py`)

Una llamada por fuente. La fuente va entera a `train` o a `test`, nunca a los dos.

```powershell
# audio de internet, para entrenar, con copias atenuadas 20 dB (el reloj oye mas bajo)
python audio-lab\tools\prepare_dataset.py "C:\ruta\original.wav" --label fire --source p2r-internet-01 --attenuate-db 20
# sesion pura del reloj (carpeta de WAV), reservada para la prueba
python audio-lab\tools\prepare_dataset.py audio-lab\data\sesion-XX-wav --label speech --source reloj-videos-01 --split test
```

- Salida por defecto: `audio-lab/data/dataset/{train,test,dudosos}/`. Nombres `<clase>.<fuente>.<n>.wav`
  (Edge Impulse toma la etiqueta antes del primer punto; las fuentes no llevan puntos).
- Los clips quedan en 1 s, mono, 16 kHz, 16 bits. Los de bebe de 3 s se cortan en tres. Se descartan los
  casi silenciosos (salvo `--keep-silence` para la clase noise).
- Si el original es mp3/m4a, convertirlo antes a WAV de 16 bits.
- Reglas: >= 20 % de cada clase para prueba y con fuentes que el modelo no vio; la prueba incluye audio del
  reloj; los clips de la sesion de referencia no se mezclan con los de entrenamiento.
- Datos de internet o de conjuntos publicos: **revisar la licencia** antes (varios conjuntos conocidos
  son de uso no comercial). Anotar fuente y licencia. Para voces, Common Voice en espanol se recuerda
  como dominio publico (CC0), pero hay que confirmarlo antes de usarlo.

## 5. Revisar balance y calidad

- Contar clips por clase y por grupo (`train`/`test`) y por fuente; comparar con las metas. Equilibrar por
  numero de ventanas, no por minutos (con paso de 500 ms un clip largo da varias ventanas).
- Ninguna fuente debe estar en `train` y `test` a la vez.
- Ninguna clase debe depender de una sola fuente (si todo el `fire` es una grabacion, el modelo
  memoriza esa grabacion).
- Escuchar algunos clips de `train` por clase y todos los de `dudosos` que se piense rescatar.

## 6. Edge Impulse

**Trabajar en una copia/version nueva; no sobrescribir el proyecto actual**, para poder volver al modelo
que funciona hoy. (Clonar el proyecto desde el panel del proyecto, o guardar una version antes de
tocarlo; confirmar con el usuario.)

1. Subir `dataset/train` como *Training* y `dataset/test` como *Testing* (el cargador de Edge Impulse
   puede inferir la etiqueta del nombre del archivo). Comprobar que las etiquetas y los conteos por clase
   coinciden con lo preparado, y que `dudosos` no se subio.
2. Impulse: ventana 1000 ms, paso 500 ms, 16 kHz, zero-pad. Bloque de procesado: empezar con MFCC como
   hoy y probar MFE (para sonidos que no son voz, Edge Impulse suele recomendar MFE; comprobarlo con los
   datos). Clasificador: la red actual como punto de partida.
3. En el entrenamiento: **activar Data augmentation**, mantener 100 ciclos y 0.005 como base. Mirar
   la matriz de confusion y, sobre todo, los errores **contra las clases de alerta** (un error entre
   `speech` y `noise` es inofensivo; uno hacia `baby-crying`, `ambulance` o `fire` no).
4. Probar el **EON Tuner** para buscar arquitectura y parametros de procesado (con el limite del plan
   gratuito).
5. Evaluar en *Model testing* con el conjunto de prueba (fuentes no vistas) y con "Live classification"
   si se puede subir audio del reloj. **La metrica que importa no es la validacion**, es la prueba con
   grabaciones no vistas.
6. Anotar cada intento (cambios, matriz, precision de prueba) en `audio-lab/data/RESULTADOS.md` o en el
   comentario de la tarjeta de Trello del modelo.

## 7. Experimento de ventana de 2 s (opcional, despues de arreglar los datos)

Decision tomada: solo despues de tener los datos limpios y como comparacion A/B con los mismos datos.

- Hay que volver a cortar los originales en clips de 2 s (los de 1 s se rellenarian con silencio): ampliar
  `prepare_dataset.py` con una duracion de clip configurable, o cortar de nuevo desde los originales.
  Los clips del reloj de 1 s no sirven: habria que recolectar volcados de 2 s.
- En el firmware: `AUDIO_BUFFER_SIZE` de `ai_module.c` pasa de 16000 a 32000 muestras (dos buffers: 128 KB en
  total en vez de 64 KB), cambian `CHUNKS_PER_WINDOW` y el preroll, y la ventana de `alert_module`
  (hoy 4 ventanas / 10 s de caducidad) debe reajustarse. Medir memoria libre y el tiempo de DSP e
  inferencia en el C6 (el log de `ei_wrapper` solo muestra el tiempo de clasificacion; agregar el del DSP).
- Comparar contra 1 s con la sesion de referencia: falsas alertas por minuto, deteccion de alarmas reales,
  latencia y memoria. Elegir con numeros.

## 8. Exportar e integrar en el firmware (cambios de firmware, no de datos)

1. En Edge Impulse: *Deployment* -> biblioteca C++, modelo **cuantizado int8**, EON Compiler activado si
   funciona con el modelo.
2. Guardar una copia de `smartwatch_project/components/ei_model` (el modelo actual) fuera del repo antes de
   reemplazar nada.
3. Reemplazar el contenido (`edge-impulse-sdk`, `model-parameters`, `tflite-model`) con el de la biblioteca
   exportada. Revisar que el `CMakeLists.txt` del componente siga siendo valido. Ojo: hoy conviven dos
   modelos compilados en `tflite-model` (`..._535757_3_...` y `..._658898_3_...`).
4. Comprobar en el firmware:
   - `EI_CLASSIFIER_LABEL_COUNT` y las etiquetas nuevas. `EI_WRAPPER_MAX_LABELS` y `ALERT_MAX_LABELS`
     son 8: sobra para 5 clases.
   - Las clases de alerta (`ambulance`, `baby-crying`, `fire`) deben seguir existiendo en
     `alert_catalog.c`. Las demas (`speech`, `noise`) no son alertas y el firmware las ignora. La UI muestra
     `<etiqueta>: <porcentaje>%` para cualquier etiqueta (`ui_notification_show_inference`), asi que
     `speech` se vera como "speech: 71%": confirmar que se ve bien en el reloj.
   - `EI_CLASSIFIER_DSP_INPUT_FRAME_SIZE` debe coincidir con `AUDIO_BUFFER_SIZE` de `ai_module.c` (16000).
5. Compilar (`idf.py build`), correr `tests/run_tests.ps1` y probar en el reloj. Un cambio de modelo es un
   commit de firmware aparte, con un mensaje que diga que modelo y que resultados.

## 9. Validar en el reloj

1. Repetir la **sesion de referencia** (paso 1) con el modelo nuevo y medirla con `analyze_session.py`.
   Comparar con la linea base repetible: alertas por minuto de `baby-crying` y `ambulance`.
2. Reproducir los sonidos reales a tres volumenes (bajo, medio, alto) y comprobar que se detectan
   ambulancia, bebe llorando y la alarma P2R: alerta completa (vibracion y pantalla encendida) y latencia.
3. Hablar cerca del reloj, ver videos, poner musica varios generos: sin alertas.
4. Ver las estadisticas de saturacion con una alarma fuerte (si satura, hay que bajar la ganancia del
   microfono o disenar la entrada).
5. Un dia de uso normal con el reloj puesto, anotando falsas alarmas y alarmas perdidas.

**Criterios de aceptacion propuestos** (confirmar con el usuario antes de darlos por buenos):

- Falsas alertas de `baby-crying` en la sesion de referencia: por debajo de ~0.2 por minuto (hoy ~3.0).
- Falsas alertas de `ambulance`: por debajo de ~0.05 por minuto (hoy ~0.3).
- Se siguen detectando las tres alarmas reales a los tres volumenes.
- Sin regresion de latencia ni de memoria en el reloj.

## 10. Cerrar la ronda

- Commits (solo cuando el usuario lo pida): datos y herramientas en la rama `audio-lab`; el modelo
  nuevo y cambios de firmware en `main` (o su rama), cada uno con su mensaje.
- Actualizar la tarjeta de Trello "Revisar el modelo de TinyML para mejorar la deteccion de sonidos"
  (checklist "Mejorar la deteccion") con resultados y numeros.
- Actualizar la memoria `model-training-plan` y este archivo con lo aprendido (parametros que
  funcionaron, tamanos de datos, errores que costaron tiempo).
- Si el contrato con el firmware cambio (clases, ventana, formato del volcado), actualizar
  `audio-lab/README.md`.

## Trampas conocidas

- **Validacion optimista:** trozos de la misma grabacion en entrenamiento y validacion. Separar siempre por fuente.
- **Clips de 1 s y 3 s mezclados:** con paso de 500 ms un clip de 3 s pesa 5 ventanas; una clase queda sobrerrepresentada.
- **Etiqueta del volcado = lo que el modelo creyo**, no la verdad. Etiquetar por sesion pura o escuchando.
- **Nivel:** el reloj oye ~10 veces mas bajo que las grabaciones de internet. No normalizar; incluir clips a varios volumenes y copias atenuadas; no entrenar solo con audio fuerte.
- **Nombres:** los puntos en la fuente rompen la inferencia de etiqueta de Edge Impulse.
- **Windows:** usar el Python de ESP-IDF (`C:\Espressif\tools\python\v6.0\venv\Scripts\python.exe`) para `capture_serial.py`; cerrar el monitor antes de abrir el puerto; `AUDIO_DIAG_DUMP` en 1 solo local, nunca en git.
- **Voces:** una clase `speech` evita que las voces se escondan en `noise` y se confundan con llanto; los errores speech<->noise no generan alertas.
- **Datos de otros:** licencia primero (varios conjuntos son no comerciales). El audio y las grabaciones no van a git.
- **Una alarma real** es mucho mas fuerte que una reproducida por un altavoz de PC: probar saturacion.
- **No subir ni compartir** grabaciones de personas sin su permiso; las del usuario hablando son suyas.
