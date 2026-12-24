# Plan de grabacion de alertas con el reloj (2026-11-23)

Objetivo: tener clips de bebe, ambulancia y fuego (alarma de humo) oidos por el MICROFONO DEL RELOJ, en train y en test.
Hoy esas tres clases no tienen ni un clip del reloj. Cada sesion es UNA fuente (nunca va a train y a test a la vez).

## Regla que evita fugas
- Sesiones de TRAIN: se reproduce audio de fuentes que ya estan en train (tesis, reserva, FSD50K train).
- Sesiones de TEST: se reproduce SOLO audio de fuentes que estan en test (nunca entran a train).
- Las 6 alarmas de la referencia NO se usan aqui.
Asi el test queda con audio del reloj y con sonidos que el modelo no vio.

## Preparacion del firmware (copia local, SIN commit)
En `smartwatch_project/main/audio_diag.h`: `AUDIO_DIAG_DUMP 1`, `AUDIO_DIAG_DUMP_ONLY_ALERTS 0`,
`AUDIO_DIAG_DUMP_INTERVAL_MS 2000` (de fabrica 4000). Compilar y flashear en COM17. Al terminar: `git checkout` del archivo y reflashear.
Prueba previa (3 min): comprobar que el puerto aguanta 1 ventana cada 2 s (contar ventanas del log). Si pierde, volver a 4000.
Solo se vuelca si el nivel supera SOUND_THRESHOLD (15); con alertas reproducidas a volumen razonable eso siempre se cumple.

## Sesiones (cada una: log `data/sesion-<nombre>.log`, una sola categoria, nada mas sonando en el cuarto)
Ventanas esperadas: 30 por minuto con intervalo de 2 s.

| Sesion | Clase | Grupo | Contenido (fuentes) | Volumen PC | Distancia | Min | Clips aprox |
|---|---|---|---|---|---|---|---|
| bebe-r01 | baby-crying | train | reserva de tesis-bebes-1-hora + tesis-baby-cry + FSD50K train | 35 % | 25 cm | 12 | 360 |
| bebe-r02 | baby-crying | train | tesis-bebes-1 + tesis-bebes-25-09 + FSD50K train | 20 % | 25 cm | 12 | 360 |
| bebe-r03 | baby-crying | train | mezcla de las anteriores, desde el celular | medio | 60 cm | 12 | 360 |
| bebe-t01 | baby-crying | TEST | tesis-bebes-2 + FSD50K test (4 autores) | 35 % | 25 cm | 10 | 300 |
| amb-r01 | ambulance | train | tesis-sirenas-compil-a (tramos distintos) + FSD50K train | 35 % | 25 cm | 12 | 360 |
| amb-r02 | ambulance | train | idem, otros tramos | 20 % | 25 cm | 12 | 360 |
| amb-r03 | ambulance | train | idem, desde el celular | medio | 60 cm | 12 | 360 |
| amb-t01 | ambulance | TEST | tesis-sirenas-compil-b + tesis-sirenas-completas + FSD50K test (conleec, otro) | 35 % | 25 cm | 10 | 300 |
| fuego-r01 | fire | train | tesis-fuego-NN de train + tesis-alarmas-a (tramos) | 25 % | 25 cm | 12 | 360 |
| fuego-r02 | fire | train | idem | 15 % | 60 cm | 12 | 360 |
| fuego-r03 | fire | train | idem, desde el celular | bajo-medio | 40 cm | 12 | 360 |
| fuego-t01 | fire | TEST | tesis-fuego-14,15,18,19,20,25,28,35,46 + tesis-alarmas-b + FSD50K test | 25 % | 25 cm | 10 | 300 |
| voz-t01 | speech | TEST | FLEURS y People's Speech de test (no entrenados) | 35 % | 25 cm | 10 | 300 |

Total: ~2 h 30 de reproduccion + montaje. Se puede hacer en 2 o 3 dias; cada sesion es independiente.

## Cuidados
- Las alarmas de humo y las sirenas son fuertes: empezar con el volumen BAJO y subir poco a poco. No usar audifonos. Proteger los oidos.
- Una alarma real puede saturar el micro: mirar `peak` y `rms` en las lineas `audio_diag` (saturado = pico cerca de 32767). Si satura, bajar volumen.
- Volumen de PC y distancia fijos dentro de una sesion, anotados en SESIONES.md. Nada mas sonando (sin TV, sin notificaciones).
- Las sesiones de volumen bajo (20 %) y 60 cm sirven para que el modelo aprenda alertas lejanas.

## Despues de cada sesion
1. `capture_serial.py` ya dejo el log. Convertir: `audiodump_to_wav.py data\sesion-X.log data\sesion-X-wav`.
2. Escuchar 10 a 15 WAV al azar (el nombre del archivo es lo que el modelo CREYO, no la verdad). Si hay mezcla, se separan o van a `dudosos`.
3. Aplicar la limpieza por nivel (clips con rms < 15 % de la mediana de la sesion van a `dudosos`).
4. `prepare_dataset.py` con `--label <clase> --source reloj-<sesion> --split train|test`. Sin copias atenuadas (ya son del reloj).
5. Anotar la sesion en `SESIONES.md` (fecha, fuentes reproducidas, volumen, distancia, minutos, log, uso).

## Lo que armo yo antes de empezar
- Un WAV de reproduccion por sesion (cortes de las fuentes indicadas, con un pitido guia al inicio) y su lista de fuentes.
- Para la sesion de celular: el mismo WAV, para copiar al celular.

## WAV de reproduccion (armados 2026-11-23)
Carpeta `data/reproduccion/` (<sesion>.wav + <sesion>.txt con fuentes y segundo de cada tanda). Script: `tools/make_playback.py`.
Se arman con los clips de 1 s del dataset, en tandas continuas de 8 s de la misma fuente, barajadas, con 5 s de silencio al inicio
(no hay pitido guia: se habria volcado y etiquetado como alerta). Las sesiones de train usan solo fuentes de train (incluye la reserva);
las de test solo fuentes de test. Ninguna tanda se repite entre sesiones de la misma clase.
Cambios frente al plan: voz-t01 dura 5.2 min (es todo el speech de test que hay); amb-r02 y amb-r03 son de compil-a (FSD50K ya se uso en amb-r01);
bebe-r02 incluye tesis-bebes-1-hora ademas de bebes-1 y 25-09 porque no alcanzaban.

## Cambio de ritmo (2026-11-23)
El volcado rinde ~11 ventanas/min (una cada ~5.5 s): lo frena el reloj, no el PC ni el intervalo (pruebas prueba-volcado*.log).
Sesiones de train alargadas: 20 min (bebe-r01..r03: 14 min, el audio de train de bebe no alcanza para mas; amb-r03: 15.6 min).
Test sigue en 10 min (voz-t01 5.2 min). Firmware local: AUDIO_DIAG_DUMP 1, ONLY_ALERTS 0, INTERVAL 2000 (audio_diag.h, sin commit).
