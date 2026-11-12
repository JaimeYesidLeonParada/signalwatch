# Reglas de etiquetado de audio para el modelo de sonidos

Proyecto de Edge Impulse: *Baby-Crying-Detection* (id 535757). Estas reglas valen para todo el audio
que se use para entrenar o probar el modelo. Si una regla cambia, se cambia aquí y se vuelve a revisar
el audio ya etiquetado.

## Decisiones tomadas (2026-11-12)

1. **Todos los clips con la misma duración y las clases equilibradas por cantidad de ventanas**, no solo por minutos.
2. **Experimento de ventana de 2 s** después de arreglar los datos, comparando contra 1 s con los mismos datos.
3. **Clase nueva `speech`** (personas hablando), separada de `noise`.

## Las 5 clases

| Clase | Es una alerta | Qué entra |
|---|---|---|
| `ambulance` | Sí | Sirena de ambulancia (todos los tonos: continuo, alternado, "yelp"), oída con claridad. |
| `baby-crying` | Sí | Llanto de bebé real, oído con claridad. |
| `fire` | Sí | Alarma de incendio o de humo: tono agudo con pitidos repetitivos (detectores, sirenas con luz estroboscópica como la P2R, alarmas de edificio). |
| `speech` | No | Voz humana **hablando**: conversación, locución, televisión, videos, podcasts, llamadas. También niños hablando. Con música o ruido de fondo suave sigue siendo `speech` si la voz domina. |
| `noise` | No | Todo lo demás (ver abajo). |

### Qué va en `noise`

- Música de cualquier género, **incluida la cantada** (las canciones con voz son música, no `speech`).
- Ambiente: calle, tráfico, motos, bocinas, viento, ventilador, agua, cocina, puertas, pasos.
- Golpes y sonidos fuertes súbitos (son los que hoy se confunden con llanto).
- Pitidos que **no** son alarma de incendio: microondas, lavadora, celular, timbres, alarmas de carro.
- Voces **no habladas**: risas, gritos, tos, suspiros, silbidos. Son justo las que se parecen a un llanto y deben quedar como `noise`.
- Silencio y ruido de cuarto (poco volumen).

## Reglas para los casos mezclados

1. **Se etiqueta por el sonido al que el reloj debe reaccionar.** Si el llanto, la sirena o la alarma se oyen con claridad al escuchar el clip, va a esa clase aunque haya otro sonido de fondo (por ejemplo, un bebé llorando con la televisión puesta).
2. **Si el sonido de alerta casi no se oye** (tapado por otro), el clip no se usa para esa clase: va a `dudosos`.
3. **Voz y música juntas:** si la voz habla y domina, `speech`; si hay canto o domina la música, `noise`.
4. **Ante la duda, `dudosos`.** Un clip mal etiquetado hace más daño que uno que no se usa.

## Carpeta `dudosos` (no se usa para entrenar hasta decidir)

- Llanto de niños mayores, gritos que podrían ser llanto, balbuceo y risas de bebé.
- Sirenas de policía y de bomberos (pendiente decidir si se tratan como `ambulance`).
- Alarmas de temblor u otras alarmas con tono agudo (pendiente: clase propia o detector por reglas).
- Cualquier clip que al escucharlo no se pueda clasificar con seguridad.

## Formato de los archivos

- WAV, mono, 16 kHz, 16 bits (lo que oye el reloj).
- **Duración: 1 s** por clip, igual que la ventana del modelo. Los clips más largos se cortan en trozos de 1 s sin solaparse. Los clips de bebé de 3 s se cortan en 3 de 1 s.
- **Se guardan siempre los originales largos.** El experimento de 2 s necesita volver a cortar desde ellos.
- **No se normaliza el volumen.** El reloj oye el audio mucho más bajo que las grabaciones de internet (pico ~2.000 contra 20.000 o más). Se incluyen clips a distintos volúmenes, y de las grabaciones de internet conviene añadir copias atenuadas unos 20 dB para parecerse al reloj (a probar).
- No se usan clips que sean casi todo silencio, salvo en la clase `noise` (silencio y ruido de cuarto).

## Nombres de archivo

Edge Impulse toma la etiqueta de lo que hay antes del primer punto. Formato:

```
<clase>.<fuente>.<número>.wav
```

Ejemplos: `speech.video-entrevista-01.0007.wav`, `noise.rock-ingles-pesado.0003.wav`,
`fire.p2r-reloj-vol-medio.0012.wav`.

La **fuente** identifica la grabación continua de la que sale el clip (un video, una sesión, un archivo
original). Es lo que permite separar entrenamiento y prueba sin mezclarlas.

## Entrenamiento y prueba

1. **Se separa por fuente, no por clip.** Todos los trozos de una misma grabación van al mismo grupo. Nunca hay clips de la misma fuente en entrenamiento y en prueba. Al subir a Edge Impulse se elige la categoría *Training* o *Testing* para cada archivo según su fuente.
2. **Prueba: al menos el 20 % de cada clase**, con fuentes que el modelo no vio.
3. **La prueba incluye audio grabado con el reloj**, por ejemplo una sesión nueva de una hora de videos que no se use para entrenar. La medida de éxito es cuántas ventanas en alerta por minuto salen con esa misma sesión (hoy ~3 por minuto de bebé) y que las alarmas reales se sigan detectando.

## Cómo se etiqueta el audio capturado con el reloj

El volcado de audio (`audio_diag`) rotula cada archivo con **lo que el modelo creyó**, no con la verdad. No se puede usar ese nombre para etiquetar.

- **Sesiones puras:** si se graba una sesión de contenido conocido (una hora de videos con gente hablando, sin llanto de bebé ni sirenas), todos los clips de esa sesión se etiquetan según el contenido de la sesión (`speech` o `noise`) sin escuchar uno por uno. Antes de usarla se escucha una muestra para confirmar que de verdad es pura.
- **Sesiones mezcladas:** se escuchan los clips y se etiquetan uno por uno.
- Los clips de alarma, ambulancia y bebé grabados con el reloj se reproducen a propósito (desde un altavoz o un video) y la sesión se etiqueta con esa clase.

## Cómo preparar los clips: `audio-lab/tools/prepare_dataset.py`

El programa corta una grabación (un WAV, o una carpeta de WAV de una misma fuente) en clips de 1 s,
mono, 16 kHz, 16 bits, sin solaparse, y les pone el nombre `<clase>.<fuente>.<número>.wav`. Lo hace en
la carpeta `dataset/train` o `dataset/test`, según `--split`.

```powershell
python tools\prepare_dataset.py ORIGEN --label CLASE --source FUENTE [--split train|test] [--attenuate-db 20]
```

- `--label`: `ambulance`, `baby-crying`, `fire`, `speech`, `noise` o `dudosos` (este se guarda aparte).
- `--source`: nombre de la grabación o sesión (minúsculas, números y guiones; sin puntos).
- `--split`: `train` (por defecto) o `test`. Una fuente va entera a un solo grupo.
- `--attenuate-db 20`: además guarda copias atenuadas (`...0001-a20.wav`) para parecerse al reloj.
- Descarta los clips casi silenciosos (`--min-rms`, por defecto 40) salvo con `--keep-silence`.
- Si el original no es WAV de 16 bits (mp3, m4a...), hay que convertirlo antes.

## Metas de cantidad (para empezar)

| Clase | Meta de ventanas de 1 s | Origen |
|---|---|---|
| `ambulance`, `baby-crying`, `fire` | 1.800 cada una (~30 min) | Mitad o más con el reloj, a varios volúmenes y distancias |
| `speech` | 3.600 (~60 min) | Voces variadas con el reloj: hombres, mujeres, niños, distancias, televisión |
| `noise` | 3.600 (~60 min) | Música, ambiente, golpes, pitidos, voces no habladas, silencio |

Las cifras son un punto de partida, se ajustan viendo la matriz de confusión.

## Licencias de audio

El audio descargado de internet o de conjuntos públicos solo se usa tras revisar su licencia. Varios
conjuntos conocidos son de uso no comercial y no sirven para un producto. Se anota la fuente y la
licencia de cada conjunto.
