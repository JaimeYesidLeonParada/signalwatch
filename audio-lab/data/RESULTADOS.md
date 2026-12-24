# Resultados de entrenamiento (Edge Impulse 1176469)

Filas = clase real. Columnas = lo que dijo el modelo.

## Experimento 1 (2026-11-27): sin aumentacion
MFCC 13/0.02/0.02/32/256/101/0/0/0.98; conv1D 8 y 16, dropout 0.25; lr 0.005; CPU; 100 ciclos (confirmados). Trabajo 56773184, 11 min 32 s.
Epoch 100/100: loss 0.6806, accuracy 0.7516, val_loss 0.6006, val_accuracy 0.7768 (se guardo el mejor por val_loss).
Lectura: train y validacion bajas y parecidas -> apunta a que al modelo le falta capacidad, no a que memorice.
Train 31383, test 10109.

### Validacion (int8): exactitud 79.0 %, perdida 0.59
| real | amb | baby | fire | noise | speech |
|---|---|---|---|---|---|
| ambulance | 78.9 | 4.7 | 2.0 | 14.3 | 0.2 |
| baby-crying | 14.1 | 75.0 | 1.8 | 8.0 | 1.1 |
| fire | 25.3 | 6.3 | 59.6 | 7.0 | 1.8 |
| noise | 6.8 | 0.9 | 0.8 | 89.0 | 2.5 |
| speech | 1.1 | 0.3 | 0.7 | 12.6 | 85.4 |

### Model testing (float32, con 'uncertain'): exactitud 63.89 %, ROC 0.94
| real | amb | baby | fire | noise | speech | uncertain |
|---|---|---|---|---|---|---|
| ambulance | 54.4 | 3.2 | 0.9 | 15.0 | 0.2 | 26.3 |
| baby-crying | 4.6 | 56.9 | 0.8 | 2.4 | 0.5 | 34.9 |
| fire | 13.1 | 3.6 | 64.9 | 0.9 | 0.7 | 16.7 |
| noise | 2.4 | 0.2 | 0.0 | 71.6 | 2.2 | 23.7 |
| speech | 0.1 | 0.0 | 0.0 | 4.6 | 80.0 | 15.2 |

### Model testing (int8, la version del reloj): exactitud 64.02 %, ROC 0.94
| real | amb | baby | fire | noise | speech | uncertain |
|---|---|---|---|---|---|---|
| ambulance | 54.7 | 3.2 | 0.9 | 14.5 | 0.2 | 26.5 |
| baby-crying | 4.7 | 56.9 | 1.0 | 2.3 | 0.5 | 34.7 |
| fire | 13.1 | 3.7 | 65.4 | 0.9 | 0.6 | 16.3 |
| noise | 2.3 | 0.2 | 0.0 | 71.7 | 2.1 | 23.8 |
| speech | 0.1 | 0.1 | 0.0 | 4.5 | 79.4 | 15.9 |

Pendiente: resultados por fuente; sesion de referencia.
Ojo: el test de ambulance y fire puede ser optimista (compil-b y alarmas-b salen de las mismas compilaciones que train).

Guardado en Edge Impulse como version `exp1-cnn8-16-sin-aumento` (proyecto 1176469).

## Experimento 2 (elegido por el usuario: opcion A)
Unico cambio: red conv1D 16 / 32 / 64 (kernel 3, dropout 0.25 tras cada una). Sin aumentacion, mismo MFCC, 100 ciclos, lr 0.005, CPU.
Duracion del trabajo: no anotada.

### Validacion (int8): exactitud 83.5 %, perdida 0.47, ROC 0.97, F1 ponderado 0.83
| real | amb | baby | fire | noise | speech |
|---|---|---|---|---|---|
| ambulance | 79.0 | 3.0 | 1.9 | 16.0 | 0.1 |
| baby-crying | 5.4 | 83.1 | 1.3 | 9.8 | 0.4 |
| fire | 18.7 | 5.1 | 66.2 | 9.2 | 0.8 |
| noise | 3.5 | 1.2 | 0.6 | 92.1 | 2.6 |
| speech | 0.3 | 0.2 | 0.3 | 6.9 | 92.3 |
F1: 0.79 / 0.85 / 0.77 / 0.82 / 0.94.

### Estimacion en el dispositivo (ESP-EYE, EON RAM optimized; no es el C6)
| | inferencia | RAM pico | flash |
|---|---|---|---|
| exp 1 (8/16) | 4 ms | 11.6 KB | 46.2 KB |
| exp 2 (16/32/64) | 15 ms | 18.9 KB | 58.6 KB |
El MFCC (354 ms estimado) no cambia entre experimentos.
### Model testing (int8): exactitud 69.63 % (exp 1: 64.02 %), ROC 0.96, F1 ponderado 0.79
| real | amb | baby | fire | noise | speech | uncertain |
|---|---|---|---|---|---|---|
| ambulance | 54.0 | 2.1 | 2.8 | 13.4 | 0.2 | 27.6 |
| baby-crying | 3.5 | 67.3 | 1.3 | 3.2 | 0.4 | 24.3 |
| fire | 9.8 | 3.6 | 69.7 | 1.8 | 0.9 | 14.2 |
| noise | 1.5 | 0.6 | 0.1 | 80.0 | 2.6 | 15.3 |
| speech | 0.0 | 0.0 | 0.0 | 5.0 | 88.4 | 6.6 |
Lectura: mejoran baby (+10), noise (+8), speech (+9), fire (+4); ambulance no mejora (54 %, valida 79 %).
Pendiente: ver por fuente donde falla ambulance.

## Evaluacion local en el PC (audio-lab/tools/eval_model, mismo SDK que el firmware)
Uso: compilar con `mingw32-make -j8 MODEL_DIR=... BUILD_DIR=data/build-eval/<nombre>`, correr `eval_model.exe eval/test.txt salida.csv`,
resumir con `python tools/eval_model/summarize.py salida.csv --sin-duplicados --fuentes ...` (umbral 0.6 como Model testing).
Con --sin-duplicados quedan 10109 ventanas, igual que Edge Impulse.

### Modelo actual del reloj (despliegue 7, 4 clases, sin speech) sobre el test nuevo: 55.56 %
| real | amb | baby | fire | noise | uncertain |
|---|---|---|---|---|---|
| ambulance | 39.4 | 27.5 | 0.3 | 17.1 | 15.8 |
| baby-crying | 2.1 | 85.8 | 0.1 | 3.6 | 8.4 |
| fire | 14.4 | 12.7 | 54.4 | 8.9 | 9.6 |
| noise | 9.4 | 4.9 | 0.0 | 69.2 | 16.4 |
| speech (sin clase) | 2.6 | 11.3 | 0.0 | 66.8 | 19.4 |
Por fuente (eval/fuentes-firmware-v7.csv): ambulance compil-b 29 % y reloj-amb-t01 26 % (ambas se van a baby-crying);
fire alarmas-b 34 % (25 % a ambulance), reloj-fuego-t01 29 %; baby tesis-bebes-2 94 % (pudo estar en su entrenamiento, sin comprobar).
Copias -20 dB dan casi el mismo resultado que el original (el MFCC normaliza el nivel).

### Exp 2 evaluado en el PC (data/modelos/exp2, C++ int8 EON): 69.72 % (Edge Impulse: 69.63 %) -> la herramienta coincide (diferencia 0.1)
Por fuente (eval/fuentes-exp2.csv), acierto exp 2 (modelo del reloj entre parentesis):
- ambulance: compil-b 61.0 (29.2), completas 63.4 (57.5), fsd50k-conleec 40.6 (59.4), fsd50k-dobroide 26.0 (68.2), fsd50k-skjor1 18.8 (65.6),
  fsd50k-extrafonia 7.7 (61.5), reloj-amb-t01 24.5 (25.9; 61 % uncertain). Las fuentes FSD50K se van a noise/uncertain.
- grabaciones del reloj en test: bebe-t01 32.6 (56.1), fuego-t01 44.2 (28.7), voz-t01 61.3, musica-01 73.7 (55.1). Mucho uncertain.
- fire: tesis-fuego-NN casi 100 %; alarmas-b 55.2 (17.5 a ambulance); fsd50k-suonidigenova 0 (24 ventanas).
- speech: fleurs 92-94 %, ps-en 77 %.
Lectura: falla en fuentes distintas a las de train (FSD50K, reloj); acierta en las parecidas a las compilaciones de la tesis.
El modelo del reloj acierta mas en FSD50K ambulance: no se sabe si vio esos sonidos (sin comprobar).

## Experimento 3 (elegido por el usuario: opcion A)
Unico cambio frente a exp 2: Data augmentation activada (Add noise High, Mask time bands Low,
Mask frequency bands Low, Warp time axis no). Misma red 16/32/64, 100 ciclos, lr 0.005, CPU.
Primer intento (job 57001411) fallo por un error interno de Edge Impulse ("password authentication failed"); el reintento termino bien.

### Validacion (int8): exactitud 81.0 % (exp 2: 83.5 %), perdida 0.55, ROC 0.96, F1 ponderado 0.81
| real | amb | baby | fire | noise | speech |
|---|---|---|---|---|---|
| ambulance | 77.6 | 6.8 | 1.5 | 14.1 | 0.0 |
| baby-crying | 5.1 | 89.3 | 0.4 | 5.3 | 0.0 |
| fire | 24.5 | 10.6 | 58.1 | 6.8 | 0.1 |
| noise | 4.8 | 4.7 | 0.5 | 88.1 | 1.9 |
| speech | 0.4 | 2.0 | 0.4 | 9.1 | 88.1 |
F1: 0.76 / 0.81 / 0.72 / 0.82 / 0.92.
Lectura: baja un poco (esperable con aumentacion); baby sube, fire baja (vuelve a irse a ambulance). Falta test y analisis por fuente.

### Model testing (int8): exactitud 67.52 % (exp 2: 69.63 %), ROC 0.95, F1 ponderado 0.79
| real | amb | baby | fire | noise | speech | uncertain |
|---|---|---|---|---|---|---|
| ambulance | 54.1 | 4.3 | 1.0 | 11.9 | 0.0 | 28.6 |
| baby-crying | 2.2 | 76.9 | 0.4 | 1.4 | 0.1 | 18.9 |
| fire | 9.2 | 5.4 | 68.5 | 0.9 | 0.3 | 15.7 |
| noise | 2.1 | 1.9 | 0.2 | 67.1 | 1.8 | 26.8 |
| speech | 0.0 | 0.2 | 0.0 | 5.2 | 80.6 | 13.9 |
F1: 0.64 / 0.80 / 0.81 / 0.73 / 0.86.
Lectura: baby sube (+9.6); ambulance y fire igual; noise (-12.9) y speech (-7.8) bajan, casi todo hacia uncertain
(noise uncertain 26.8 frente a 15.3). Pendiente: analisis por fuente (grabaciones del reloj).

### Evaluacion local exp 3 (deploy version 2): 67.50 % (EI 67.52 %). Por fuente en eval/fuentes-exp3.csv
Exp 2 -> exp 3 (% acierto):
- reloj: bebe-t01 32.6 -> 58.3, fuego-t01 44.2 -> 52.7, amb-t01 24.5 -> 24.5, musica-01 73.7 -> 50.1, voz-t01 61.3 -> 43.5 (62 ventanas).
- ambulance FSD50K: conleec 40.6 -> 48.8, dobroide 26.0 -> 35.1, skjor1 y extrafonia igual (18.8, 7.7). compil-b 61 -> 59.
- baby FSD50K sube en todas (p. ej. erdie 28.9 -> 57.9, kennysvoice 63.9 -> 88.9); tesis-bebes-2 76.1 -> 83.3.
- noise y speech bajan en todas las fuentes, sobre todo hacia uncertain.
- Falsas alertas (noise predicho como ambulance/baby/fire): 2.2 % -> 4.2 % de las ventanas de noise.
Lectura: la aumentacion ayuda a bebe y algo a fuego/ambulancia de otras fuentes; empeora noise/speech y duplica las falsas alertas.
Ambulancia del reloj sigue en 24.5 %.

## Experimento 4 (elegido por el usuario: opcion A)
Unico cambio frente a exp 3: Add noise Low (antes High). Mask time Low, Mask freq Low, Warp no. Misma red y ajustes.

### Validacion (int8): exactitud 82.8 % (exp 2: 83.5 %, exp 3: 81.0 %), perdida 0.50, ROC 0.97, F1 ponderado 0.83
| real | amb | baby | fire | noise | speech |
|---|---|---|---|---|---|
| ambulance | 81.5 | 6.3 | 1.3 | 10.9 | 0.1 |
| baby-crying | 5.1 | 88.5 | 0.9 | 5.1 | 0.5 |
| fire | 23.3 | 7.2 | 64.3 | 5.0 | 0.2 |
| noise | 6.9 | 2.9 | 0.5 | 86.6 | 3.0 |
| speech | 0.6 | 0.9 | 0.4 | 7.7 | 90.3 |
F1: 0.78 / 0.84 / 0.76 / 0.83 / 0.93.
Lectura: entre exp 2 y exp 3; ambulance la mejor de los tres en validacion. Noise -> ambulance 6.9 % (exp 2: 3.5) a vigilar en test.

### Model testing (int8): exactitud 69.28 % (exp 2: 69.63, exp 3: 67.52), ROC 0.96, F1 ponderado 0.80
| real | amb | baby | fire | noise | speech | uncertain |
|---|---|---|---|---|---|---|
| ambulance | 59.4 | 3.9 | 1.6 | 9.3 | 0.1 | 25.6 |
| baby-crying | 2.4 | 79.1 | 0.7 | 1.6 | 0.1 | 16.1 |
| fire | 10.3 | 5.2 | 70.9 | 1.0 | 0.6 | 11.9 |
| noise | 3.8 | 1.1 | 0.3 | 64.1 | 2.2 | 28.6 |
| speech | 0.0 | 0.2 | 0.0 | 4.2 | 82.9 | 12.6 |
F1: 0.67 / 0.82 / 0.82 / 0.72 / 0.87.
Lectura: mejor de los tres en ambulance, baby y fire; peor en noise (64.1). Falsas alertas en noise 5.2 % (exp 2: 2.2, exp 3: 4.2).

### Evaluacion local exp 4 (deploy version 3): 69.27 % (EI 69.28 %). Por fuente en eval/fuentes-exp4.csv
Acierto exp 2 / exp 3 / exp 4:
- reloj: amb-t01 24.5 / 24.5 / 28.8, bebe-t01 32.6 / 58.3 / 54.5, fuego-t01 44.2 / 52.7 / 56.6, voz-t01 61.3 / 43.5 / 59.7, musica-01 73.7 / 50.1 / 49.7.
- ambulance FSD50K: dobroide 26.0 / 35.1 / 50.6, skjor1 18.8 / 18.8 / 43.8, conleec 40.6 / 48.8 / 38.8.
- baby: tesis-bebes-2 76.1 / 83.3 / 86.4; FSD50K sube en casi todas.
Falsas alertas por ventana (noise/speech predicho como alerta), exp 2 / exp 3 / exp 4:
- reloj-musica-01: 2.7 / 6.9 / 8.1 % (como ambulance: 1.6 / 3.5 / 6.0)
- tesis-ruido-test-med: 4.6 / 4.4 / 6.3 %; test-ini: 1.2 / 4.3 / 4.5 %; voz: casi 0 en los tres.
Lectura: exp 4 detecta mejor las alertas; exp 2 da menos falsas alertas, sobre todo con musica grabada por el reloj.
Son ventanas sueltas: falta medir vibraciones reales con la logica de alert_module.

## Sesion de referencia simulada en el PC (2026-12-07)
Herramientas: eval_model sobre referencia.wav -> sim_alerts (alert_module.c del firmware, una ventana cada 2000 ms,
sin umbral de volumen) -> reference_report.py. Salidas en eval/referencia/.
Alerta = ventana con nivel MEDIUM o HIGH (cada una es una vibracion). Bloques sin alarma: 35.0 min, 1049 ventanas.

| modelo | ambulance/min | baby/min | fire/min | total/min | musica (amb / baby / fire) |
|---|---|---|---|---|---|
| reloj v7 | 1.40 | 12.01 | 0 | 13.4 | 2.40 / 13.58 / 0 |
| exp 2 | 1.00 | 0.63 | 0.57 | 2.2 | 3.00 / 1.90 / 1.20 |
| exp 3 | 1.34 | 1.49 | 0.40 | 3.2 | 3.79 / 4.59 / 0.90 |
| exp 4 | 1.95 | 1.54 | 0.74 | 4.2 | 4.59 / 3.89 / 1.30 |
Voces: casi 0 en exp 2/3/4 (v7: 11-13 baby/min). La mayoria de falsas alertas viene de musica y ruidos.
Objetivo del LEEME (baby < 0.2/min, ambulance < 0.05/min): ningun modelo lo cumple.

Tramos de alarma (alertas correctas / ventanas): exp 2, 3 y 4 avisan en los 12 tramos; exp 2 algo menos en bebe-alto (7/10)
y humo-alto (5/8), exp 4 9/10 y 7/8. Los tres detectan tambien bebe-bajo y humo-otra-habitacion porque aqui no hay umbral de volumen.

Control con el modelo del reloj (v7): simulado 12.0 baby/min y 1.4 ambulance/min; el reloj real dio 7.8 y 1.5 (log referencia-base-02).
Por ventana: 40 % frente a 35 % de alertas de bebe. Las falsas alertas se parecen; la simulacion es algo pesimista.
Pero en alarmas no coincide: v7 simulado confunde el humo con bebe (0/8, 3/8, 0/8) y en el reloj real lo detecto (7/8, 8/8, 1/1).
El micro y el parlante cambian el sonido del detector de humo: las alarmas hay que confirmarlas en el reloj.

## Ajuste de alert_module simulado (2026-12-07, sin tocar el firmware)
Copias de alert_module.c en build-eval/variantes con ALERT_TOP_SAMPLES 2 (firmware), 3 o 4; umbral de vibrar 0.6
(MEDIUM, firmware) o 0.7 (solo HIGH, reference_report.py --nivel-min 3).
Grabaciones del reloj: ventanas de test en su orden, una cada 2050 ms (originales, sin copias -a20).
Columnas: falsas/min en la referencia | tramos de alarma de la referencia avisados | % de ventanas con aviso correcto
en amb-t01 / bebe-t01 / fuego-t01 | falsas/min con musica del reloj (musica-01).

| modelo | regla | ref falsas/min | ref tramos | reloj amb / bebe / fuego | reloj musica/min |
|---|---|---|---|---|---|
| exp 2 | top2 0.6 (actual) | 2.20 | 12/12 | 45 / 58 / 72 % | 0.24 |
| exp 2 | top3 0.6 | 0.97 | 12/12 | 23 / 39 / 58 % | 0 |
| exp 2 | top2 0.7 | 0.97 | 12/12 | 27 / 42 / 61 % | 0.24 |
| exp 3 | top3 0.6 | 1.74 | 12/12 | 29 / 80 / 62 % | 0.60 |
| exp 4 | top2 0.6 (actual) | 4.23 | 12/12 | 53 / 88 / 89 % | 2.70 |
| exp 4 | top3 0.6 | 2.12 | 12/12 | 37 / 77 / 77 % | 0.91 |
| exp 4 | top2 0.7 | 2.83 | 12/12 | 33 / 76 / 84 % | 0.91 |
| exp 4 | top4 0.6 | 0.92 | 12/12 | 17 / 55 / 59 % | 0.32 |
| reloj v7 | top2 0.6 (actual) | 13.42 | 10/12 | 46 / 89 / 53 % | 7.47 |
Tabla completa (4 modelos x 6 reglas) en la sesion del 2026-12-07; se rehace con build-eval/variantes/sim_topN.exe.
Lectura: endurecer la regla baja las falsas alertas de la referencia a la mitad o menos, pero en las grabaciones del
reloj baja mucho el aviso de ambulancia (ya debil). Ninguna regla arregla las dos cosas: el limite es el modelo/datos.
El retraso hasta la primera alerta en la referencia sube poco (max 6-10 s con top3).

## Prueba nueva (test-v2, 2026-12-22): linea base para el experimento 5
Test = 11142 archivos (10990 sin repetidos): el anterior, menos 26 clips repetidos de tesis-sirenas-completas, mas amb-t02, musica-t02,
sirenas y musica limpias de FSD50K. Medido en el PC, int8, umbral 0.6. No comparable con el 69 % anterior.

| % acierto | exp 2 | exp 4 |
|---|---|---|
| total | 66.92 | 65.96 |
| ambulance / baby / fire | 52.1 / 67.3 / 69.7 | 57.6 / 79.1 / 70.8 |
| noise / speech | 70.3 / 88.5 | 55.3 / 82.9 |
| noise tomado por alerta | 6.1 | 9.6 |
| reloj: amb-t01 / amb-t02 | 24.5 / 18.8 | 28.8 / 29.2 |
| reloj: musica-01 / musica-t02 | 73.7 / 45.9 | 49.7 / 29.2 |

## Experimento 5 (datos nuevos, misma configuracion que el experimento 4)
Unico cambio frente a exp 4: los datos (Training 30603, Test 10990). Red conv1D 16/32/64, dropout 0.25, 100 ciclos, lr 0.005, CPU,
aumentacion con ruido Low, bandas de tiempo y frecuencia Low, sin warp.
Con 100 ciclos fallo dos veces por el limite de 60 min (estimado 1h41m50s y despues 2h17m11s, con los mismos ajustes): la velocidad del
servidor varia mucho; exp 3 y 4 cupieron con 100 ciclos y mas clips. Se lanzo con 45 ciclos: SEGUNDO cambio frente a exp 4.

### Validacion exp 5 (int8, 45 ciclos): exactitud 79.8 %, perdida 0.57. Duracion: cerca de 1 h (52-54 s por ciclo)
| real | amb | baby | fire | noise | speech |
|---|---|---|---|---|---|
| ambulance | 62.3 | 10.0 | 1.7 | 26.0 | 0 |
| baby-crying | 2.2 | 85.1 | 0.3 | 12.1 | 0.2 |
| fire | 19.8 | 6.6 | 59.8 | 13.6 | 0.2 |
| noise | 2.2 | 2.9 | 0.3 | 93.3 | 1.3 |
| speech | 0.1 | 0.1 | 0 | 14.8 | 85.0 |

F1: 0.66 / 0.82 / 0.74 / 0.82 / 0.91. Ciclos 36-45: loss 0.656-0.662 sin bajar; val_loss oscila 0.548-0.614 (mejor: ciclo 43, 0.5482, el
guardado). Lectura: estancado, 45 ciclos bastan con esta configuracion. Se inclina a noise: ambulance -> noise 26.0 %. Validacion no
comparable con exp 4 (cambiaron los datos). Falta el test.

### Evaluacion local exp 5 (deploy version 4, test-v2, int8, umbral 0.6): 63.06 % (exp 2: 66.92, exp 4: 65.96)
| % acierto | amb | baby | fire | noise | speech | noise tomado por alerta |
|---|---|---|---|---|---|---|
| exp 5 | 32.7 | 72.5 | 60.4 | 80.7 | 77.5 | 3.7 |

Reloj: amb-t01 18.7, amb-t02 4.2, bebe-t01 54.5, fuego-t01 20.9, voz-t01 35.5, musica-01 80.2, musica-t02 61.0.
Referencia simulada: 12/12 tramos; falsas/min amb 0.34, baby 0.66, fire 0.20 = 1.20 (exp 2: 2.20, exp 4: 4.23).

No separa peor, puntua mas bajo las alertas. AUC (alerta frente a noise+speech) exp 2 / 4 / 5: ambulance 0.903 / 0.892 / 0.905;
baby 0.968 / 0.965 / 0.970; fire 0.964 / 0.949 / 0.963. Solo reloj: ambulance 0.830 / 0.784 / 0.850; baby 0.898 / 0.921 / 0.929;
fire 0.898 / 0.913 / 0.873 (en incendio del reloj exp 5 es el peor).

Umbral por clase (misma logica de alert_module; comprobada contra sim_alerts: 0 diferencias en 3768 por modelo). Umbrales amb/baby/fire:
| modelo y umbrales | ref falsas/min | tramos | musica-01/min | musica-t02/min | aviso amb-t01 / amb-t02 / bebe / fuego % |
|---|---|---|---|---|---|
| exp 2, 0.6 | 2.20 | 12/12 | 0.24 | 3.46 | 45 / 31 / 58 / 72 |
| exp 4, 0.6 | 4.23 | 12/12 | 2.70 | 7.11 | 53 / 52 / 88 / 89 |
| exp 5, 0.6 | 1.20 | 12/12 | 0.44 | 4.80 | 27 / 0 / 85 / 45 |
| exp 5, 0.4/0.6/0.4 | 2.32 | 12/12 | 1.12 | 6.43 | 63 / 42 / 85 / 69 |
| exp 5, 0.4/0.7/0.4 | 1.95 | 12/12 | 0.80 | 5.09 | 63 / 42 / 77 / 69 |
Ojo: umbrales elegidos mirando estos mismos datos, asi que las cifras son optimistas; hay que confirmarlas en el reloj.
Sesiones del reloj puestas en secuencia cada 2.05 s (las capturas reales iban mas espaciadas): sirve para comparar, no como tasa real.

### Exp 5 en el firmware (2026-12-22, aprobado por el usuario; sin commit)
Reemplazada la biblioteca en `smartwatch_project/components/ei_model` (se conserva su CMakeLists.txt; copia del anterior en
`modelos/firmware-v7/`). Salen los dos modelos compilados viejos (535757 y 658898). `idf.py build` bien: binario 794208 bytes (antes
782816), 24 % libre. Tests del PC: 15/15. Umbral aun en 0.6 para todas. Falta: probarlo en el reloj y despues el umbral por clase.

### Umbral por clase en el firmware (2026-12-22, opcion A aprobada; sin commit)
Probado por el usuario con el modelo y umbral 0.6: arranca, 5 clases, voz como speech, detecta llantos y ambulancia (videos de YouTube).
Tiempo: red 386 ms (v7: 61), del buffer al resultado ~1.8 s (v7: 1.3 s).
`alert_catalog.c` tiene `vibrate_pct`: ambulance 40, baby-crying 70, fire 40; LOW 10 puntos antes, HIGH 10 despues. Agregado ademas: para
vibrar, la segunda mejor muestra debe llegar a 0.2 (con umbral >= 60 % se cumple siempre); sin eso un pico aislado vibraria con 40 %.
Con 60 % en todas la salida de sim_alerts es identica a la anterior. Referencia simulada con 40/70/40: 1.83 falsas/min (amb 1.14, baby 0.29,
fire 0.40), 12/12 tramos. Reloj: aviso amb-t01 61 %, amb-t02 40 %, bebe-t01 77 %, fuego-t01 64 %; musica-01 0.79/min, musica-t02 4.32/min.
Tests 15/15. Falta: sesion de referencia real en el reloj (linea base v7: 7.8 baby/min y 1.5 ambulance/min).

### Prueba en el reloj con umbral por clase 40/70/40 (2026-12-22, hecha por el usuario, sin registro de serie)
- Ambulancia: reconoce mas sonidos que antes, ya no solo unos concretos. Bebe: mas rapido y con mas sonidos; rara vez llega al 90 %.
- INCENDIO: no se activo con ninguno de los sonidos probados (no se sabe cuales). La simulacion daba 12/12 tramos: en esta clase no predice lo
  que pasa en el reloj. El modelo v7 si detecto humo en la sesion de referencia real (alto 8/7, medio 8/8, bajo 1/1): posible retroceso.
  En test-v2, exp 5 acierta fire en reloj-fuego-t01 solo 20.9 % (la mitad de las ventanas las ve como noise). El usuario quiere tratarlo
  con procesamiento de senales, aparte del modelo.
- 10 min de musica: 1 "posible llanto" y 1 "posible ambulancia", las dos con una trompeta sonando.
- Ruido fuerte: avisa bien pero no enciende la pantalla (decision anterior, b78e906). El usuario quiere cambiarlo: tarjeta en Trello (TODO).
- Impresion general del usuario: mejor que los modelos anteriores, mucho mejor que el primero.

### Sesion de referencia REAL en el reloj, exp 5 con umbrales 40/70/40 (2026-12-22, log referencia-exp5-01.log)
Alineada con el audio por correlacion con las puntuaciones simuladas. OJO: el reloj oyo mas bajo que en la linea base (rms por bloque x0.4-0.6
en casi todos; misma referencia), asi que la comparacion NO es limpia: hay menos ventanas (629 frente a 839 sin alarmas) y varias alarmas
no superaron el umbral de volumen. Causa sin confirmar (volumen del parlante o distancia).
| 37.6 min sin alarmas | v7 | exp 5 |
|---|---|---|
| alertas baby / ambulance / fire | 295 / 56 / 0 | 17 / 16 / 5 |
| total por minuto | 9.35 | 1.01 |
| % de ventanas analizadas con alerta | 41.8 | 6.0 |
| episodios (alertas de una clase separadas > 10 s) | 61 | 13 |
Por bloque exp 5 (total/min): voces es 0, voces en 0.19, musica 2.5, ruidos 1.7. Objetivo (baby < 0.2, ambulance < 0.05) NO cumplido: 0.45 y 0.43.
Alarmas exp 5 (ventanas / alertas correctas): bebe alto 8/4 (otras 4 alertas de ambulancia), medio 4/4, bajo 0, bebe2 medio 1/0; ambulancia alto 10/10,
medio 6/5, bajo 0, lejana 9/7; humo alto 6/6 (fire 0.57-0.98), medio 0, bajo 0, otra habitacion 0 ventanas.
El humo SI se detecta en el reloj con este detector a volumen alto: queda descartado que la clase fire no funcione en absoluto; falta saber que sonidos
probo el usuario. v7 analizo humo medio (8/8), aqui no llego a analizarse por el nivel mas bajo.

### Alarmas repetidas con volumen comparable (2026-12-22, calibracion-exp5-01.log y referencia-alarmas-exp5-01.log)
Calibracion: rms mediana 439 (v7, mismos 2 min: 498; sesion larga de exp 5: 375). Avisos / lecturas contando solo las lecturas del propio
tramo (sin la memoria de 10 s del anterior; la replica en Python coincide con el nivel del reloj en las 3 sesiones, 0 diferencias):
| tramo | v7 | exp 5 |
|---|---|---|
| bebe alto / medio / bajo / bebe2 medio | 10/11, 4/10, 0/0, 6/7 | 7/8, 0/9, 0/3, 4/6 |
| ambulancia alto / medio / bajo / lejana | 12/13, 10/11, 1/3, 10/11 | 8/10, 8/10, 0/2, 7/9 |
| humo alto / medio / bajo / otra habitacion | 6/8, 7/8, 0/0, 0/0 | 6/7, 5/7, 0/1, 0/0 |
Tramos con al menos un aviso: v7 9, exp 5 7. Exp 5 pierde bebe-medio (baby 0.25-0.64, bajo el umbral 0.7) y ambulancia-bajo (2 lecturas aisladas).
Umbral de bebe con puntuaciones reales (falsas en la sesion larga, que sono mas bajo / bebe-medio): 0.7: 0.45/min, 0/9; 0.6: 0.74, 1/9;
0.5: 1.14, 5/9. Humo: descartado el retroceso con este detector; sin saber que sonidos de incendio probo el usuario.

### Decision (2026-12-24)
El usuario aprobo el experimento 5 con umbrales 40/70/40 como modelo del MVP: va en `main`. Los objetivos de falsas alertas
(baby < 0.2/min, ambulance < 0.05/min) siguen sin cumplirse (0.45 y 0.43 en la sesion de referencia).
