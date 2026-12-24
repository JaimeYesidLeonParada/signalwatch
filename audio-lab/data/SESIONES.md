# Sesiones grabadas con el reloj

Una sesion = una fuente = una clase (sesion pura). Sin esta tabla no se puede etiquetar bien.
El nombre de los WAV del volcado (audiodump-<id>-<etiqueta>.wav) es lo que el modelo CREYO, no la verdad.

| Sesion | Fecha | Clase | Contenido | Volumen / distancia | Dispositivo | Minutos | Log | Uso |
|---|---|---|---|---|---|---|---|---|
| voces-01 | 2026-11-12 | speech | Voces (videos, conversacion). Sin musica, sirenas ni llanto | medio / distancia habitual | parlante PC | 57 | sesion-voces-01.log (775 clips en sesion-voces-01-wav) | **TRAIN** (decidido 2026-11-20). APROBADA como pura: se escucharon la mayoria de los clips "baby-crying" y "ambulance" y ninguno traia bebe ni sirena; los "noise" que se oyeron eran voz baja |
| musica-01 | 2026-11-13 | noise | Musica variada con cantante: rock en ingles, rock en espanol, boleros, salsa (videos de YouTube; enlaces sin anotar) | medio / distancia habitual | parlante PC | ~30 de sesion (completar); 737 s de audio guardado | sesion-musica-01.log (737 clips en sesion-musica-01-wav) | **TEST** (decidido 2026-11-20). APROBADA como pura: el usuario escucho ~10 clips, incluidos los "baby-crying" y "ambulance"; ninguno traia llanto ni sirena |
| ruidos-01 | 2026-11-13 | noise | Sonidos de YouTube: trafico, calle, lluvia, cocina y electrodomesticos | medio-alto / distancia habitual | parlante PC | ~60 de sesion; 1000 s de audio guardado | sesion-ruidos-01.log (1000 clips en sesion-ruidos-01-wav) | **TRAIN** (decidido 2026-11-20). APROBADA como pura: el usuario escucho varios clips, incluidos los de baby-crying y ambulance; ninguno traia alarmas, bebes ni ambulancias |
| ambiente-01 | 2026-11-13 | noise | Ambiente de la habitacion (silla, teclado del computador, ruidos leves). El reloj solo analiza cuando el nivel de sonido supera el umbral (SOUND_THRESHOLD 15), por eso hay pocos clips | habitual / sin parlante | ambiente real | 35 de sesion; 32 s de audio guardado | sesion-ambiente-01.log (32 clips en sesion-ambiente-01-wav) | **TRAIN** (decidido 2026-11-20). APROBADA como pura: el usuario escucho todos los clips; solo sonidos leves, ninguna alarma, bebe ni ambulancia |

Medidas de ambiente-01: rms mediana 394 (p10 189, p90 810, max 3871), pico mediana 3614, 1 saturado.
El modelo actual los clasifico: noise 23, baby-crying 8 (24 %), ambulance 1 (3 %): 9 falsas alarmas.

Medidas de ruidos-01: rms mediana 446 (p10 277, p90 690), pico mediana 3935, 0 saturados.
El modelo actual los clasifico: noise 654, baby-crying 196 (20 %), ambulance 148 (15 %), fire 2: 346 falsas alarmas (35 %).

Medidas de musica-01: rms mediana 300 (p10 229, p90 497), pico mediana 1670, 0 saturados (mas bajo que voces: subir un poco el volumen la proxima vez).
El modelo actual los clasifico: noise 488, baby-crying 125 (17 %), ambulance 123 (17 %), fire 1: 248 falsas alarmas (34 %).

Medidas de voces-01: rms mediana 629 (p10 379, p90 899), pico mediana 4533, 1 clip saturado.
El modelo actual los clasifico: noise 577, baby-crying 149 (19 %), ambulance 49 (6 %): 198 falsas alarmas.

## Reparto train / test (decidido 2026-11-20)
- Train: voces-01 (speech), ruidos-01 y ambiente-01 (noise), FLEURS y People's Speech sobrantes (speech), FSD50K dev limpio
  (baby-crying, ambulance con policia aceptada, fire), originales de la tesis (Baby-Crying, Sirens, Alarma-Fuego), menos ~20 % por clase.
- Test: musica-01 entera (noise), ~20 % de FLEURS/People's Speech, ~20 % de cada clase de alerta (fuentes enteras), y la referencia de 42 min (no se entrena).
- Pendiente: grabar con el reloj alarmas de entrenamiento (distintas a las 6 de la referencia). Hoy las clases de alerta no tienen audio del reloj.
- Pendiente: escuchar 10 a 15 de los 246 WAV de salida-musica para decidir si son speech.
- Preparado 2026-11-20 (data/dataset): reloj-voces-01, reloj-ruidos-01, reloj-ambiente-01 (train); reloj-musica-01 (test);
  ps-en-train 437 / ps-en-test 125 y fleurs-es-train 680 / fleurs-es-test 189 (speech). Excluidos 10 clips de People's Speech que
  comparten grabacion con la referencia. FLEURS no trae hablante: puede haber la misma voz en train y test.

## Originales de la tesis preparados (2026-11-23, data/dataset)
Origen: `<carpeta local de la tesis>\Sonidos\` (no se borra). Clips de 1 s, 16 kHz mono, cada uno con
copia atenuada 20 dB (`-a20`). Una fuente nunca esta en train y test a la vez. No se usan `Baby-Laughing` ni `Unknown`.

| Clase | Fuente (nombre en dataset) | Origen | Grupo | Clips (antes de limpiar) |
|---|---|---|---|---|
| baby-crying | tesis-bebes-1-hora / tesis-baby-cry / tesis-bebes-1 / tesis-bebes-25-09 | Baby-Crying (compilaciones) | train | 1443 / 460 / 255 / 182 |
| baby-crying | tesis-bebes-2 | Baby-Crying, grabacion completa | test | 577 |
| ambulance | tesis-sirenas-compil-a | Sirens, `Sonidos-Sirenas` hasta el min 74 | train | 3254 |
| ambulance | tesis-sirenas-compil-b | Sirens, ultimo 20 % de `Sonidos-Sirenas` | test | 814 |
| ambulance | tesis-sirenas-completas | Sirens, `Sirenas-Completas` | test | 187 |
| fire | tesis-fuego-NN (38 grabaciones) | Alarma-Fuego | train | ~2400 |
| fire | tesis-fuego-14,15,18,19,20,25,28,35,46 | Alarma-Fuego | test | ~650 |
| fire | tesis-alarmas-a / tesis-alarmas-b | Alarms (alarmas de humo), 80 % hasta el min 68 / ultimo 20 % | train / test | 3392 / 841 |
| noise | tesis-ruido-train-1 / -2 | Noise (`Ruido-Ambiente`, sin las 161 copias) | train | 1599 / 1605 |
| noise | tesis-ruido-test-ini / -med / -fin | Noise, 3 bloques de 90 trozos | test | 255 / 270 / 267 |

- Noise de la tesis: mordiscos, paquetes, carro, calle y al final murmullo de gente sin palabras (escuchado 2026-11-23 por el usuario: es noise).
- Duplicados exactos en Alarma-Fuego: 1=9, 2=3, 7=8 (quedan los dos en train, pesan doble).
- El corte 80/20 de Sonidos-Sirenas y de Alarms es dentro de una misma compilacion (test algo optimista).
- Se descartaron clips con rms < 40 (silenciosos).

### Balance y limpieza (2026-11-23)
- Tope 35 % por fuente en train: `tesis-bebes-1-hora` 1443 -> 483 y `tesis-alarmas-a` 3392 -> 1285 (repartidos parejo). Lo quitado esta en
  `dataset/reserva/train/` (6134 archivos, se puede devolver).
- Clips con rms < 15 % de la mediana de su fuente (pausas entre pitidos o silencio) en fire, ambulance y baby-crying (train y test, no los de reloj)
  movidos a `dataset/dudosos/` (619 clips, 1238 archivos): train fire 255, ambulance 122, baby 27; test fire 165, ambulance 42, baby 8.
- Muestra de calidad (8 clips por clase en `data/muestra-calidad/`, escuchada por el usuario): todo correcto salvo fire 02 y 08 (pausas, ya
  limpiadas) y ambulance 07 (fondo poco claro, sin resolver; revisar con los falsos positivos de la referencia).
- Ambulance sigue con una sola fuente en train (tesis-sirenas-compil-a): falta FSD50K y audio del reloj.

### Estado del dataset (clips de 1 s, sin copias atenuadas)
| Clase | train | test |
|---|---|---|
| noise | 4236 | 1529 |
| fire | 3417 | 1310 |
| ambulance | 3132 | 959 |
| speech | 1892 | 314 |
| baby-crying | 1353 | 569 |
Pendiente: FSD50K limpio (paso 3), audio del reloj para las alertas, mas speech en test.

### FSD50K dev limpio preparado (2026-11-23)
Clips con decision MANTENER de `fsd50k-dev/revision.csv` (las REVISAR de ambulance y fire quedaron fuera por ahora). Fuente = autor
(`fsd50k-<autor>`; todos los clips de un autor van al mismo grupo). Licencias CC0 y CC-BY (detalle en `fsd50k-dev/revision.csv`).
- baby-crying: 18 autores; train 261 clips, test 104 (4 autores, 27 % de los segundos).
- ambulance: 17 autores; train 249 clips, test 162 (2 autores, entre ellos conleec con 6 clips largos, 44 % de los segundos).
- fire: 5 autores; train 45 clips, test 19 (2 autores).
Totales tras sumar FSD50K (clips de 1 s, sin copias atenuadas; sin repetir la limpieza por nivel de dudosos en estos clips):
baby-crying 1614 / 673, ambulance 3381 / 1121, fire 3462 / 1329 (train / test).

## Sesiones de alertas y voz grabadas con el reloj (2026-11-23 a 2026-11-25)
Plan en `PLAN-GRABACION.md`; fuentes y segundo de cada tanda en `reproduccion/<sesion>.txt`. Firmware local con volcado de todas las
ventanas (sin commit). Ventanas de 1 s; ninguna saturada. Fuente en el dataset = `reloj-<sesion>`; `r` = train, `t` = TEST. Sin copias atenuadas.

| Sesion | Clase | Reproduccion | Volumen / distancia | Ventanas | Apartadas al escuchar | Al dataset | Revision |
|---|---|---|---|---|---|---|---|
| bebe-r01 | baby-crying | parlante PC | 35 % / 25 cm | 194 | 2 | 192 | muestra 10 |
| bebe-r02 | baby-crying | parlante PC | 20 % / 25 cm | 195 | 0 | 195 | muestra 10 |
| bebe-r03 | baby-crying | celular | medio / 60 cm | 192 | 0 | 192 | muestra 10 |
| bebe-t01 | baby-crying | parlante PC | 35 % / 25 cm | 140 | 0 | 138 | muestra 10 |
| amb-r01 | ambulance | parlante PC | 35 % / 25 cm | 277 | 0 | 275 | muestra 10 |
| amb-r02 | ambulance | parlante PC | 20 % / 25 cm | 270 | 0 | 270 | muestra 10 |
| amb-r03 | ambulance | celular | medio / 60 cm | 194 | 0 | 194 | muestra 10 |
| amb-t01 | ambulance | parlante PC | 35 % / 25 cm | 139 | 0 | 139 | muestra 10 |
| fuego-r01 | fire | parlante PC | 25 % / 25 cm | 279 | 1 | 278 | muestra 10 |
| fuego-r02 | fire | parlante PC | 15 % / 60 cm | 94 | 17 | 77 | COMPLETA |
| fuego-r03 | fire | celular | bajo-medio / 40 cm | 271 | 1 | 270 | muestra 10 |
| fuego-t01 | fire | parlante PC | 25 % / 25 cm | 129 | 0 | 129 | muestra 10 |
| voz-t01 | speech | parlante PC | 35 % / 25 cm | 75 | 13 | 62 | COMPLETA |

- Volumenes y distancias: los del plan. Clips apartados en `sesion-<nombre>-wav/excluidos/` (puro ruido, silencio o solo vibracion).
- En las sesiones con "muestra 10" puede quedar algun clip de puro ruido sin detectar (en las muestras aparecieron 2 en bebe-r01, 1 en
  fuego-r01 y 1 en fuego-r03). Los dos de bebe-r01 si tenian llanto en el audio reproducido.
- Limpieza por nivel (rms < 15 % de la mediana de la sesion): 2 clips de bebe-t01 y 2 de amb-r01 a `dataset/dudosos/`.

### Vibracion del reloj en las grabaciones (2026-11-25)
- El motor vibra con las alertas (nivel medio o alto) y la captura sigue: muchas ventanas traen el zumbido. Pasa tambien en uso normal.
- Estimado con las marcas de tiempo de los logs (`vibracion-sesiones.json` por ventana; `vibracion-dataset.csv` por clip del dataset).
  Comprobado de oido en 10 clips de amb-r01: coincidio en 9 (marco uno de mas, no se le escapo ninguno). No incluye la vibracion de "ruido fuerte".
- DECISION del usuario: dejar los clips con vibracion y entrenar asi (es como oira el reloj). Si los resultados son malos: primero agregar
  ruido y voz con vibracion; si no basta, filtrar o regrabar sin motor.
- Clips del reloj con motor >= 0.1 s: train baby 423/579, ambulance 533/739, fire 310/625, noise 239/1032, speech 94/775;
  test baby 108/138, ambulance 101/139, fire 51/129, noise 118/737, speech 0/62.
- En todo el train, aprox.: baby 19 %, ambulance 13 %, fire 8 %, noise 6 %, speech 5 %.
- Comprobaciones obligatorias despues de entrenar:
  1. Ruido sin alerta, con y sin vibracion (musica-01, segun vibracion-dataset.csv; ademas los clips de solo vibracion apartados de
     voz-t01): si con vibracion hay claramente mas falsas alarmas, el modelo asocia el zumbido con una alerta.
  2. Alertas de test, con y sin vibracion: si acierta mucho menos en las limpias, depende del zumbido (pista debil: las limpias no son
     una muestra al azar).
  3. En el reloj: que despues de una falsa alarma no se quede alertando en cadena.

### Estado del dataset tras las sesiones del reloj (clips de 1 s, sin copias atenuadas)
| Clase | train | test |
|---|---|---|
| noise | 4236 | 1529 |
| ambulance | 4120 | 1260 |
| fire | 4087 | 1458 |
| baby-crying | 2193 | 811 |
| speech | 1892 | 376 |

### FSD50K eval: llantos de bebe (2026-11-25)
- 17 audios `Crying_and_sobbing` que mencionan bebe (CC0 / CC-BY), de `Fhrozen/FSD50k` (clips/eval). Audio en `fsd50k-eval/baby-crying/`;
  autor, licencia, enlace y decision en `fsd50k-eval/revision.csv`. Escuchados todos por el usuario: MANTENER 15, EXCLUIR 22693 y 244456.
- Fuente = autor (`fsd50k-<autor>`), con copia atenuada 20 dB en train y test (igual que la tanda dev). Ninguno estaba ya en el dataset.
  TEST: morgantj, erdie, boilingsand, kennysvoice (87 clips). TRAIN: the-yura, monotraum, gvido, mushroomjesus, pawsound (75 clips).
- Limpieza por nivel (rms < 15 % de la mediana de la fuente): 11 clips a `dataset/dudosos/`. 1 clip silencioso descartado.
- baby-crying tras sumarlos: train 2268, test 898 (tesis-bebes-2: 569, el 63 % del test).

### OpenSLR 72: voz en espanol de Colombia (2026-11-25)
- https://www.openslr.org/72/ , CC BY-SA 4.0 (copia en `openslr72/LICENSE`), Copyright 2018-2019 Google, Inc. Audio 48 kHz 16 bit.
- 330 audios (110 MB) sacados de los ZIP con descargas parciales: 10 frases al azar por cada voz (semilla 3; 16 de mujer, 17 de hombre).
  Lista, grupo y texto en `openslr72/seleccion.csv`.
- Voz = genero + numero central del nombre del archivo. Que ese numero identifique al hablante es una inferencia (el indice no lo dice);
  16 numeros aparecen en mujeres y hombres, por eso cada numero va completo a un solo grupo. TEST: 02436, 04310, 05223, 06136 (8 voces).
- Fuente en el dataset = `slr72-<genero><numero>`, sin copias atenuadas (como FLEURS y People's Speech). El usuario escucho 12 audios: todos
  una persona hablando.
- Limpieza por nivel (rms < 15 % de la mediana de la voz): 132 clips a `dataset/dudosos/`.
- Agregados: train 928, test 289. speech queda en train 2820, test 665.
- **EXCLUIDO (decision del usuario, 2026-11-25):** ATRIBUCIONES.md prohibe CC-BY-SA y se mantiene la regla. Los clips (train 928,
  test 289, dudosos 132) se movieron a `excluido-licencia/slr72/`; NO entrenar con ellos. speech vuelve a train 1892, test 376.

### FLEURS es_419, segundo lote (2026-11-25)
- 150 audios de la parte `train` y 50 de la parte `test` (`hf/google_fleurs-es_419-lote2-{train,test}/`, 74 MB). Sin audio identico a los 150
  anteriores (se omitieron 15 repetidos) ni a los 57 de FLEURS de la referencia; ninguna frase igual a las de la referencia (por texto).
- Fuentes `fleurs-es2-train` y `fleurs-es2-test`, sin copias atenuadas. El usuario escucho 10 audios: todos una persona hablando.
- FLEURS no identifica al hablante: puede haber la misma persona en train y test.
- Descartados 143 clips silenciosos; limpieza por nivel (rms < 15 % de la mediana de la fuente): 174 a `dataset/dudosos/`.
- Agregados: train 1403, test 488. speech queda en train 3295, test 864.

### Recuperacion de la reserva de bebe (2026-11-25)
- De `tesis-bebes-1-hora`: 51 clips de la reserva a `dataset/dudosos/` (rms < 15 % de la mediana de la fuente) y 502 recuperados a train,
  repartidos a lo largo de la grabacion, con sus copias -a20. La fuente queda en 969 de 2770 (35 %, el tope). Quedan 407 en la reserva.
- Revisado: ninguna fuente esta en train y test, y ningun audio identico esta en los dos.

### Estado actual del dataset (2026-11-25; reemplaza las tablas anteriores)
| Clase (sin copias -a20) | train | test |
|---|---|---|
| noise | 4236 | 1529 |
| ambulance | 4120 | 1260 |
| fire | 4087 | 1458 |
| speech | 3295 | 864 |
| baby-crying | 2770 | 898 |

Ademas hay copias -a20: 12238 en train y 4002 en test.

### Copias atenuadas de voz (2026-11-25)
- 2520 copias -a20 de la voz descargada de train (FLEURS y People's Speech); no de la voz grabada con el reloj. speech en train: 5815 archivos.

## Audio repetido entre fuentes (2026-11-25) - limpieza aplicada el 2026-11-26 (ver al final)
La revision anterior ("ningun audio identico en train y test") solo comparaba copias exactas y NO detecta estas repeticiones.
- Apartado de test: `fire.fsd50k-freeicecream12` (14 archivos, a `excluido-fuga/test/`): es el sonido 124734, igual a tesis-fuego-01 y -09 (train).
- Busqueda por parecido (espectrograma y despues correlacion de onda, tramos de 2 s) entre la tesis y FSD50K / alarmas de la referencia.
  Resultado completo en `repetidos-candidatos.csv`. Con correlacion de onda >= 0.75:
  - Referencia en TRAIN: 369848 (detector de humo cercano) en tesis-alarmas-a (0.999, 15/15 tramos); 321712 (llanto, eguaus) en
    tesis-baby-cry (0.992) y tambien en tesis-bebes-2, que es TEST (0.953).
  - FSD50K test en tesis train: 124734 tambien en tesis-alarmas-a (0.993); 31482 en tesis-sirenas-compil-a (0.999); 391181 y 351770 en
    tesis-baby-cry (0.987 / 0.841); 259606 y 259608 en tesis-bebes-1 (0.928 / 0.971).
  - FSD50K train en tesis test: 371303, 332162 y 151081 en tesis-bebes-2 (0.929 / 0.905 / 0.794).
- Falta: ubicar todos los clips afectados, revisar tesis train contra tesis test, y las grabaciones del reloj que reprodujeron esos tramos.

### Revision completa clip por clip (2026-11-25) - aun sin quitar nada mas
- Cada clip de train y reserva buscado en todo el test y en el audio de la referencia (incluye voces, musica y ruidos); el test contra la
  referencia. Confirmado = correlacion de onda >= 0.75 en 1 s. Detalle en `repetidos-clips.csv`; ventanas del reloj en `repetidos-reloj.csv`.
- Originales de train afectados: fire 1137 de 4087 (28 %), baby-crying 206 de 2770, ambulance 140 de 4120, speech 26, noise 2
  (cada uno con su copia -a20). Reserva: fire 18. Test que coincide con la referencia: baby-crying 32, speech 2.
- Reloj: ubicacion fiable en bebe-r01/r02/r03/t01 y fuego-r01 (ventanas afectadas 41, 9, 13, 6, 124); fuego-t01 0. Ubicacion POCO fiable
  en amb-r01/r02/r03 y fuego-r02/r03 (sus cifras no sirven para filtrar).
- Pares para confirmar de oido en `pares-repetidos/`. Scripts de la busqueda: solo en la carpeta temporal de la sesion.
- Oido por el usuario (9 pares de 1 s): "se parecen pero no suenan exactamente igual". Verificacion: pares 01, 02, 05, 06 y 08 miden 0.96 a 0.99;
  03 y 07 son debiles (diferencia solo 5 dB por debajo); 04 es casi un tono puro (poco concluyente solo). Tramos de 10 s (`pares-repetidos/largos/`),
  alineando cada segundo: fuego 43~46 y 41~46 0.98-1.00 en los 10 s; ambulancia compil-a~dobroide 0.98-1.00 en 9 de 10; llanto
  baby-cry~bebes-2 0.91-0.98 en 5 de 10 (los otros 5 no coinciden). Pendiente: que el usuario escuche los largos.
- Pares largos oidos por el usuario: fuego y ambulancia "muy parecidos"; llanto "diferentes". En el par de llanto, la medida por cuartos de
  segundo muestra trozos de ~1 s iguales (0.90-0.98, nivel a menos de 1 dB) alternados con trozos distintos.
- Plan calculado sin mover nada: `repetidos-plan.json`.

### Limpieza aplicada (2026-11-26, opcion A aprobada por el usuario)
- Regla: coincidencia fuerte = onda >= 0.9 o 3 o mas clips seguidos con el mismo desfase. Fuente de train con 30 % o mas: sale entera
  (incluye tesis-baby-cry, 34 %). Son criterios practicos, no garantizan encontrar toda repeticion.
- Movido, nada borrado; cada archivo anotado en `excluido-fuga/movidos.csv` (4487 archivos con copias):
  - fuentes enteras o coincidencias fuertes (train y reserva): fire 1159 (13 de la reserva), baby-crying 487, ambulance 124, speech 23.
  - fuentes tesis-fuego que salieron enteras: 13 (06, 07, 08, 10, 16, 17, 40-45, 47).
  - test que coincide con la referencia: baby-crying 26, speech 2.
  - reloj: baby-crying 65 (bebe-r01 37, r02 9, r03 13, t01 6), fire 117 (fuego-r01) y fuego-r02 completa (77).
  - se conservan amb-r01..r03 y fuego-r03 (hasta 5 % de lo reproducido afectado; ubicacion poco fiable).
- Tope del 35 % de tesis-bebes-1-hora: 294 clips vuelven a `dataset/reserva/train` (queda en 675 de 1930).
- Los clips de las fuentes apartadas que estaban en `dataset/dudosos/` siguen ahi: no recuperarlos.
- Verificacion con la misma busqueda (resultado anterior en `repetidos-clips-antes.csv`; el nuevo en `repetidos-clips.csv`):
  train-en-test 1463 -> 38, train-en-referencia 72 -> 4, test-en-referencia 34 -> 6. Ninguna con onda >= 0.9 ni tramo de 3 o mas clips.
  Sin audio identico entre train y test; ninguna fuente en los dos. La busqueda no incluye los clips del reloj.
- Aprobado despues por el usuario: apartadas 67 ventanas del reloj que reprodujeron otros clips de las fuentes apartadas
  (bebe-r01 39, bebe-r03 20, fuego-r01 8). Para el tope de tesis-bebes-1-hora volvieron 31 clips mas a la reserva
  (queda en 644 de 1840; reserva de bebe: 732 originales). Limpieza de repetidos terminada con estos criterios.
- Fuentes por encima del 35 % de su clase en train: ambulancia compil-a 75 % (antes 73 %), fire tesis-alarmas-a 43 % (antes 29 %),
  speech fleurs-es2-train 43 %, noise ruido-train-1 y -2 38 % cada una.

| Clase | train originales / archivos | test originales / archivos |
|---|---|---|
| noise | 4236 / 7440 | 1529 / 2321 |
| ambulance | 3996 / 7253 | 1260 / 2381 |
| fire | 2739 / 5055 | 1451 / 2773 |
| speech | 3272 / 5769 | 862 / 862 |
| baby-crying | 1840 / 3219 | 866 / 1600 |


### Busqueda de ambulancias y llantos (2026-11-26)
- Descargados con aprobacion del usuario: `fsd50k-eval/ambulance/` (123085, 238228, 321753, 378257, 380664; 86 s; CC0 salvo 123085 CC-BY,
  autor extrafonia). Sin coincidencias >= 0.75 con dataset ni referencia. PENDIENTE: escucharlos antes de agregarlos.
- BABYCRY-UJM-AXA (https://zenodo.org/records/19205929, CC BY 4.0 segun la ficha): solo se bajo el indice del ZIP (12.3 MB,
  `babycry-ujm-axa/indice/`). Acepta peticiones por rango: se pueden bajar audios sueltos. 107312 audios de 1000 bebes.
- Muestra de 10 audios de 10 bebes (aprobada; 5.7 MB) en `babycry-ujm-axa/muestra-10/` (32 bits float, 44.1 kHz; pico -15 a -31 dBFS).
  Copias para oir (16 bits, pico -6 dB, no usar para entrenar) en `muestra-10-oir/`. PENDIENTE: escucha del usuario.
- Escucha del usuario (2026-11-26): los 10 de BABYCRY son llanto, sin otros sonidos fuertes y cercanos a lo que debe oir el reloj.
  Los 5 de ambulancia de FSD50K eval son ambulancia (algunos alejandose): MANTENER. Aun no se agregan al dataset (falta el reparto).
- 2026-11-26, aprobado: reparto de ambulancias, descarga de 300 llantos y opcion A (volumen original, sin copias -a20 en BABYCRY).
  Ambulancias agregadas con -a20: train 238228, 378257, 380664 (55 clips); test 123085, 321753 (29). Ambulancia queda en
  train 4051 originales (compil-a 3008, 74 %) y test 1289.
- BABYCRY: 300 audios de 300 bebes en `babycry-ujm-axa/sel-300/` (214.9 MB; CRC verificado; 32 bits float, 44.1 kHz). Reparto por bebe
  en `indice/seleccion-300.csv` (225 train, 75 test). Sin coincidencias >= 0.75 con dataset ni referencia (sin contar clips del reloj).
  Segundos completos: train 884 (8 con rms < 40), test 266. PENDIENTE: escucha de `muestra-300-oir/` antes de agregarlos.
- Escucha del usuario (2026-11-26) de `muestra-300-oir/`: azar-01..09 son llanto; suave-01..03 (75_8, 419_5, 96_7; -64 a -66 dBFS) son
  personas hablando: BABYCRY tiene audios mal etiquetados. Excluidos en `babycry-ujm-axa/indice/excluidos.csv`. El siguiente mas
  silencioso esta en -54.4 dBFS. El tono (autocorrelacion) no separo habla de llanto. PENDIENTE: oir `muestra-300-borde/` (puestos 4 a 15).
- Escucha de `muestra-300-borde/` (2026-11-26): borde-01..11 son llanto; borde-12 (937_1, -50.9 dBFS) es el sonido de una puerta: excluido.
  El volumen no basta para filtrar. Preparadas pistas con los que faltan en `revision-pistas/` (primero test; lista con tiempos en cada .txt).
  PENDIENTE: escucha del usuario antes de agregar BABYCRY al dataset.
- Escucha de las pistas de test (2026-11-26): `test-01` a `test-03` todo llanto. Con lo oido antes, los 75 audios de BABYCRY de test estan
  revisados y son llanto. PENDIENTE: pistas `train-01` a `train-09`; despues agregar train y test.
- Escucha de las pistas de train (2026-11-26): todo llanto. Los 296 audios agregados fueron oidos por el usuario.

### BABYCRY agregado y estado actual (2026-11-26; reemplaza las tablas anteriores)
- Una fuente por bebe (`babycry-b<id>`), volumen original, sin copias -a20: train 221 bebes / 872 clips (4 segundos silenciosos
  descartados), test 75 bebes / 266 clips. Copias de 16 bits usadas: `babycry-ujm-axa/sel-300-pcm16/`. La muestra de 10 no se agrego.
- Reserva: vuelven 469 clips de tesis-bebes-1-hora (con -a20) para llegar al tope: 1113 de 3181 (35 %). Quedan 263 en la reserva.
- Ninguna fuente en train y test; ningun llanto identico en los dos. Lo nuevo se comparo antes de agregarlo (sin coincidencias >= 0.75).

| Clase | train originales / archivos | test originales / archivos |
|---|---|---|
| noise | 4236 / 7440 | 1529 / 2321 |
| ambulance | 4051 / 7363 | 1289 / 2439 |
| fire | 2739 / 5055 | 1451 / 2773 |
| speech | 3272 / 5769 | 862 / 862 |
| baby-crying | 3181 / 5029 | 1132 / 1866 |

### Musica para train (2026-11-26)
- Decision del usuario: grabar `musica-02` (noise, train) con musica de YouTube; licencia sin confirmar (ver ATRIBUCIONES.md).
  Canciones distintas de musica-01 y de la referencia. PENDIENTE: grabar y anotar canciones y enlaces.
- `musica-02` grabada (2026-11-26): 30.6 min de captura, sin reinicios; 255 ventanas (~4.3 min de audio) en `sesion-musica-02-wav/`.
  PENDIENTE: escucha de `sesion-musica-02-pistas/` antes de agregarla a train; canciones y enlaces sin anotar.
- Escucha del usuario (2026-11-26) de las 5 pistas (los 255 clips): todo bien (sin habla suelta, sirenas, alarmas ni llanto).
  Agregada a train como `noise.reloj-musica-02` (255 clips, sin -a20). noise train queda en 4491 originales. Licencia sin confirmar.
  Canciones y enlaces: sin anotar.
- `musica-03` grabada (2026-11-26): 38.0 min de captura, sin reinicios; 512 ventanas en `sesion-musica-03-wav/` (rms mediana 441;
  ninguna identica a musica-01 o -02; vibracion estimada en 39). PENDIENTE: escucha de `sesion-musica-03-pistas/` antes de agregarla a train.
- Escucha del usuario (2026-11-26) de las pistas de `musica-03`: todo bien. Agregada a train como `noise.reloj-musica-03` (512 clips,
  sin -a20). Licencia sin confirmar; canciones y enlaces sin anotar. Musica en noise train: 767 clips de 5003 originales (15 %).
- 2026-11-26: firmware restaurado (`audio_diag.h` como en git; build y 15/15 pruebas) y confirmado por el usuario en el reloj.

## Edge Impulse: copia antes del reentrenamiento (2026-11-27)
- El usuario guardo la version 3 del proyecto 535757: `v7-4clases-antes-reentreno`, privada. Pantalla: validacion 95 %, test 91 %, 2h 29m 3s de muestras.
- La pantalla dice que para volver a una version anterior se importa en un proyecto nuevo.
- Las notas anteriores sumaban unas 2 h de audio del modelo viejo: no coincide con 2h 29m (falta ver las cifras por clase).
- Plan Developer segun la pagina de precios: 60 min por trabajo, 3 proyectos privados, no publica limite de datos; licencia para I+D y preproduccion (revisar antes de distribuir el modelo).
- Proyecto nuevo creado por el usuario: ID 1176469 (el 535757 queda sin tocar).
- Conteo local antes de subir: train 31423, test 10261 (coincide con la tabla final). Preparada `subida-prueba/` con 10 copias de train (2 por clase).
- Subida de prueba (10 archivos) en 1176469: 5 etiquetas con 2 cada una, 10 s, todo en Training.
- Preparada `subida/{train,test}/<clase>/` con enlaces duros a dataset/ (test 10261, train 31423; conteos por clase iguales a la tabla final).
- Test subido a 1176469: quedo en 10109 (2h48m29s) de 10261. Revision local: 152 archivos identicos a otro dentro de test (todos ambulance; en los ejemplos, repetidos dentro de tesis-sirenas-compil-b). Cuadra exacto; se infiere que Edge Impulse acepta uno de cada grupo.
- En train hay 40 identicos (todos fire; en los ejemplos, tesis-fuego-01 y tesis-fuego-09). Se esperan 31383. La verificacion anterior de audio identico solo comparaba train contra test.
- Train subido a 1176469: Training 31383 (lo esperado), Test 10109, total 11h31m32s (= 41492 s, cuadra), reparto 76/24. Sin aviso de limite de datos reportado. Siguiente: crear el impulse.
- Impulse en 1176469: 1000/500 ms, 16 kHz, zero-pad, MFCC (13, 0.02, 0.02, 32, 256, 101, 0, 0, 0.98: valores leidos del model_variables.h del firmware) + Classification, 5 clases. Target ESP-EYE.
- Features generadas: 31383 ventanas, 17:33 a 17:40 (~7 min). Estimado ESP-EYE: MFCC 354 ms, RAM 15 KB (no representa al C6). En el explorador hay un grupo pequeno de fire aislado: revisar que audios son antes de entrenar.
- Grupo aislado de fire en el explorador: el usuario reviso muestras de tesis-fuego-13 (0106, 0112, 0175 y otras del grupo): las que pudo oir son alarma de incendio (la describio como "PIR"). Se dejan en train.
- Experimento 1 (opcion A, elegida por el usuario): sin aumentacion, arquitectura por defecto (650 -> reshape 13 -> conv1D 8 -> dropout 0.25 -> conv1D 16 -> dropout 0.25 -> flatten -> 5 clases). Pedido: 100 ciclos, lr 0.005, CPU, validacion 20 %, sin auto-peso de clases. Inicio 17:47.
- Experimento 1 terminado con exito (int8, validacion): exactitud 79.0 %, perdida 0.59, ROC 0.96. Hora de fin no anotada. lr 0.005 y CPU vistos en pantalla (ciclos no visibles).
  Matriz (fila = real; orden amb/baby/fire/noise/speech):
  ambulance 78.9/4.7/2.0/14.3/0.2 ; baby 14.1/75.0/1.8/8.0/1.1 ; fire 25.3/6.3/59.6/7.0/1.8 ; noise 6.8/0.9/0.8/89.0/2.5 ; speech 1.1/0.3/0.7/12.6/85.4.
  F1: 0.73/0.79/0.72/0.81/0.89. Falta: Model testing.

## Datos para el experimento 5 (2026-12-07)
- Decisiones del usuario: "ambulance" = cualquier sirena de vehiculo de emergencia (ambulancia, policia, bomberos);
  musica nueva solo con licencia CC0 / CC-BY (FSD50K).
- Candidatos en `candidatos-exp5/` (sirenas.csv, musica-train.csv, musica-test.csv). Musica sin clips ni autores de la
  referencia, max 30 s por autor, autores de test distintos de los de train.
- Descargado con aprobacion (2026-12-07), Fhrozen/FSD50k, tamano comprobado: 21 sirenas (eval, 5.2 min, 27.6 MB) en
  `fsd50k-eval/ambulance-exp5/`; musica 272 clips dev (40.3 min, 112 autores) en `fsd50k-dev/musica-exp5/` y
  127 clips eval (20.4 min, 73 autores) en `fsd50k-eval/musica-exp5/` (321 MB).
- Sirenas para escuchar (30 = 21 nuevas + 9 de fsd50k-dev apartadas antes) en `candidatos-exp5/sirenas-escuchar/`.
- Sirenas escuchadas por el usuario (2026-12-07): MANTENER todas menos 20 (30823 Heigh-hoo, highway_patrol) y
  21 (371179 SamsterBirdies), EXCLUIR. Decision en `candidatos-exp5/sirenas.csv`. Con las 5 de FSD50K eval ya aprobadas: 9.2 min, 24 autores.
- Reparto de sirenas por autor (2026-12-07; columna `grupo` de sirenas.csv): test = dobroide, Skjor1, extrafonia (ya en test),
  ikbenraar, drewkelly, Motion_S (7 clips, 2.6 min); train = 18 autores restantes + eaglechopper y kristynavom98 (26 clips, 6.6 min).
- WAV de reproduccion en `reproduccion/exp5/` (tools/make_playback_list.py: clips enteros normalizados a rms -20 dBFS,
  pico <= -1 dBFS, barajados, 1 s entre clips, 5 s al inicio; 44.1 kHz):
  amb-r04/r05/r06 (sirenas train, 7.1 min, seeds 41/52/63), amb-t02 (sirenas test dos pasadas 0 y -8 dB, 5.6 min),
  musica-r04 (131 clips, 21.4 min) y musica-r05 (141 clips, 23.5 min) = mitades por autor de musica-train; musica-t02 (22.6 min).
  Al volcar ~11 ventanas/min: ~75 por sesion de sirenas, ~230-250 por sesion de musica.

### Sesion amb-r04 (2026-12-09)
- Sirenas train exp5 (`reproduccion/exp5/amb-r04.wav`), parlante PC 35 %, reloj a 25 cm, 7.2 min. Firmware: modelo v7 con volcado
  (audio_diag.h DUMP 1, ONLY_ALERTS 0, INTERVAL 2000, sin commit). Captura con el python de ESP-IDF 6.0
  (`C:\Espressif\tools\python\v6.0\venv\Scripts\python.exe`; el python del sistema no tiene pyserial).
- 95 ventanas (13.2/min), 0 saturadas, rms mediana 517. Modelo v7: ambulance 58 %, baby 22 %, noise 19 %, fire 1 %.
- Escucha del usuario: muestra de 12 (11 con sirena) y TODOS los "noise" (18): sin sirena 18, 47, 49, 70, 94, 98 -> `excluidos/`.
  Quedan 89 clips para ambulance (train). Leccion: en las proximas sesiones de sirenas, escuchar todos los clips "noise".

### Sesion amb-r05 (2026-12-09)
- Sirenas train exp5 (`reproduccion/exp5/amb-r05.wav`), parlante PC 20 %, reloj a 60 cm, 7.2 min. Mismo firmware de volcado.
- 64 ventanas (8.8/min; menos por el umbral de volumen), 0 saturadas, rms mediana 321. Modelo v7: ambulance 56 %, noise 23 %, baby 17 %, fire 3 %.
- Escucha del usuario: todos los "noise" (15) y muestra de 10 del resto. Sin sirena (todos "noise"): 128, 132, 165, 183, 184 -> `excluidos/`.
  Quedan 59 clips para ambulance (train).

### Sesion amb-r06 (2026-12-09)
- Sirenas train exp5 (`reproduccion/exp5/amb-r06.wav`) desde el celular, volumen medio, reloj a 60 cm, 7.2 min. Mismo firmware de volcado.
- 92 ventanas (12.7/min), 0 saturadas, rms mediana 350. Modelo v7: ambulance 55 %, noise 26 %, baby 19 %.
- Escucha del usuario: TODOS los clips. Sin sirena 20 -> `excluidos/`: 11 "noise" (249, 257, 264, 271, 273, 285, 286, 287, 300, 301, 302),
  6 "baby-crying" (212, 247, 259, 269, 279, 303) y 3 "ambulance" (230, 231, 275). Quedan 72 clips para ambulance (train).
  Con el celular tambien fallan clips que el modelo llamo ambulancia o bebe: en sesiones con celular, escuchar todo.
- Total sirenas nuevas grabadas para train: 89 + 59 + 72 = 220 clips.

### Sesion amb-t02 (2026-12-11, TEST)
- Sirenas test exp5 (`reproduccion/exp5/amb-t02.wav`: 7 clips, pasada a 0 dB y otra a -8 dB), parlante PC 35 %, reloj a 25 cm, 5.8 min.
  Antes de grabar el reloj no enviaba nada: se reinicio con esptool (`--after hard-reset chip-id`, python de ESP-IDF 6.0).
- 70 ventanas (12.1/min), 0 saturadas, rms mediana 381. Modelo v7: ambulance 40 %, noise 40 %, baby 20 %.
- Escucha del usuario: TODOS. Sin sirena 22 -> `excluidos/` (10, 13, 14, 15, 20, 21, 29, 30, 31, 33, 41, 42, 43, 44, 47, 48, 53, 54,
  55, 69, 70, 71). Quedan 48 clips para ambulance (test). Son grabaciones de calle: la sirena no suena en todo el clip.
- Pendiente al armar el dataset: los clips limpios de FSD50K (sobre todo los de calle) tienen tramos sin sirena; revisarlos antes
  de cortarlos en ventanas de 1 s con etiqueta ambulance.

### Sesion musica-r04 (2026-12-11)
- Musica FSD50K train exp5, primera mitad por autor (`reproduccion/exp5/musica-r04.wav`, 131 clips), parlante PC 35 %, reloj a 25 cm, 21.6 min.
- 289 ventanas (13.4/min), 0 saturadas, rms mediana 440. Modelo v7: noise 49.5 %, baby 41.9 %, ambulance 8.3 %, fire 0.3 %;
  alertas de bebe 5.36/min.
- Escucha del usuario: muestra de 15 de las 146 ventanas que v7 llamo alerta (9 bebe, 5 ambulancia, 1 fuego): todas solo musica.
  Los 289 clips van a noise (train).

### Sesion musica-r05 (2026-12-11)
- Musica train exp5, segunda mitad (141 clips, `reproduccion/exp5/musica-r05.wav`), desde el celular a volumen medio, reloj a 60 cm.
- 249 ventanas (421..669, sin huecos), 24.0 min, 0 saturadas, rms mediana 314. v7: baby 45.8 %, noise 39.4 %,
  ambulance 13.3 %, fire 1.6 % (4.26 alertas de bebe/min).
- Escucha del usuario: muestra de 20 (12 llamadas alerta, 8 ruido): todo musica, pero 438 "parece ambulancia".
  Por el tiempo, 438 cae en el clip 252848 (phreaque, "INSO tuning", CC-BY, 21.4 s): un tono de afinacion que suena
  a sirena. Se excluyen las 5 ventanas de ese clip (436-440) -> `excluidos/`, y 252848 NO entra como musica limpia.
  Quedan 244 clips para noise (train).

### Sesion musica-t02 (grabada 2026-12-11, revisada 2026-12-15) - PRUEBA
- Musica test exp5 (127 clips, 73 autores que no estan en train, `reproduccion/exp5/musica-t02.wav`), parlante PC 35 %, reloj a 25 cm.
- 305 ventanas (838..1142, sin huecos; la 1143 quedo cortada por el Ctrl+C), 22.8 min, 0 saturadas, rms mediana 390.
  v7: noise 61.1 %, baby 30.7 %, ambulance 7.2 %, fire 1.0 % (4.60 alertas de bebe/min, 0.31 de ambulancia/min).
- Escucha del usuario: las 119 ventanas que v7 llamo alerta: todas musica o ruido, sin llantos ni ambulancias claras.
  Los 305 clips van a noise (test).

### Sesion hogar-r01 (2026-12-15)
- Ruidos reales de casa, sin parlante, reloj conectado por USB. Entre la primera y la ultima ventana: 14.3 min.
- Solo 19 ventanas (61..79, sin huecos; 19 disparos = 19 ventanas), 0 saturadas, rms mediana 161. Nivel de disparo: mediana 16,
  maximo 35 (umbral 15): casi todos los ruidos fueron muy suaves o lejanos. v7: 14 noise, 4 baby, 1 ambulance (62, 1.00); 0 alertas.
- Escucha del usuario: los 19, todos ruido muy leve. Van a noise (train).
- Se graba hogar-r02 con ruidos fuertes y a menos de 30 cm.

### Sesion hogar-r02 (2026-12-15)
- Ruidos reales de casa, sin parlante, reloj por USB y cerca de la fuente: aparatos (licuadora, aspiradora, secador, extractor o
  ventilador), agua cayendo con fuerza, platos y ollas, cajones, puertas, llaves y bolsas.
- 97 clips (87..183, sin huecos; 86 y 184 cortadas al abrir y cerrar la captura), 21.5 min, 0 saturadas, rms mediana 235.
  v7 (98 ventanas): noise 66.3 %, baby 26.5 %, ambulance 7.1 %; 17 alertas de bebe y 2 de ambulancia.
- Escucha del usuario: los 97, todos ruido; en algunos se oye la vibracion del reloj. Van a noise (train).

### Armado del dataset exp 5 (decisiones 2026-12-21)
- compil-a (3008 clips en train, 74 % de ambulance): opcion A, tope 1500 (~50 %) elegidos para conservar al menos uno de cada sonido
  distinto (agrupacion por espectro medio: ~609 grupos con parecido >= 0.95). Lo que sale va a `dataset/reserva/train`.
- Musica limpia FSD50K: opcion A, hasta 3 s por pista (~813 train, ~381 test), sin 252848.
- Correccion: 238228, 378257, 380664 (train) y 123085, 321753 (test) YA estaban en el dataset desde 2026-11-26: no se agregan otra vez.
  Sirenas limpias nuevas: 23 en train (328 clips de 1 s) y 5 en test (127), cortadas en `candidatos-exp5/sirenas-1s/`.
- Revision previa con exp2 y exp4 (`candidatos-exp5/sirenas-1s-revision.csv`): train se acepta sin escuchar si algun modelo da
  ambulance >= 0.6; test solo si los dos. El resto lo escucha el usuario (`candidatos-exp5/escuchar-sirenas-{train,test}/`).
- Escucha del usuario (2026-12-22): sin sirena 34 de 149 en train y 22 de 95 en test (detalle en `sirenas-1s-revision.csv`).
  Sirenas limpias: 294 clips en train y 105 en test, con copia -a20.
- Aplicado a `dataset/` (cada archivo en `exp5-nuevo/cambios.csv`): 1508 originales de compil-a con sus -a20 (3016 archivos) a
  `dataset/reserva/train`; quedan 1500 que cubren los 609 grupos (maximo 6 por grupo, `exp5-nuevo/compil-a.csv`). Agregado: sirenas
  limpias, grabaciones del reloj (869 train, 353 test) y musica limpia sin -a20 (780 train, 370 test; una pista sin clip util).
- Busqueda de audio repetido (misma idea que en noviembre, reescrita en C; control correcto): lo nuevo de train contra test y referencia,
  el train anterior contra lo nuevo de test, y lo nuevo de test contra la referencia. Sin coincidencias salvo:
  - 19 clips de test de tesis-sirenas-completas (44-46, 58-65, 67-70, 156-159) son las mismas grabaciones que las sirenas nuevas de train
    de guitarguy1985, daveincamas y unclesigmund. PENDIENTE: decide el usuario (propuesta: sacarlos de test).
  - noise.fsd50k-musica-meg.0005 se parece a una sirena de compil-b (onda 0.81): no se agrego.
- Sin audio identico entre train y test; ninguna fuente en los dos.

| Clase | train originales (reloj) / archivos | test originales (reloj) / archivos |
|---|---|---|
| ambulance | 3057 (959) / 5155 | 1442 (187) / 2697 |
| baby-crying | 3181 (461) / 5029 | 1132 (132) / 1866 |
| fire | 2739 (423) / 5055 | 1451 (129) / 2773 |
| noise | 6432 (2448) / 9636 | 2204 (1042) / 2996 |
| speech | 3272 (775) / 5769 | 862 (62) / 862 |
| Total | 30644 archivos | 11194 archivos |
- Opcion A aprobada (2026-12-22): 26 clips de tesis-sirenas-completas (43-47, 57-71, 155-160) y sus -a20 (52 archivos) pasan de test a
  `excluido-fuga/test/`. Test queda en 11142 archivos (ambulance 1416 originales).
- `subida-exp5/{train,test}/{1-nuevos,2-reponer}/<clase>/` (enlaces duros). 2-reponer = lo que se queda de compil-a (train) y de
  tesis-sirenas-completas (test), para volver a subirlo tras borrar esas dos fuentes en Edge Impulse. SIN SUBIR: falta aprobacion.
- Aprobado y hecho por el usuario en 1176469 (2026-12-22): borradas tesis-sirenas-compil-a (6016, Training) y tesis-sirenas-completas
  (374, Test); subida `subida-exp5/` completa. Totales vistos: Training 30603 y Test 10990, los dos iguales a lo esperado.
