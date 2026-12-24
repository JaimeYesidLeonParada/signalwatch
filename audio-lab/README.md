# audio-lab

Todo lo que tiene que ver con **los datos de audio y el entrenamiento del modelo** de SignalWatch:
recolectar audio con el reloj, etiquetarlo, prepararlo para Edge Impulse y evaluar el resultado.
**No es firmware**: el firmware del reloj está en [`../smartwatch_project`](../smartwatch_project).

La idea es que esta carpeta se pueda separar más adelante en su propio proyecto sin tocar el
firmware (ver [Separarlo en su propio repositorio](#separarlo-en-su-propio-repositorio)).

## Contenido

| Carpeta | Qué hay |
|---|---|
| [`docs/etiquetado-de-audio.md`](docs/etiquetado-de-audio.md) | Reglas de etiquetado: las 5 clases, casos mezclados, formato, nombres, entrenamiento y prueba |
| [`tools/capture_serial.py`](tools/capture_serial.py) | Guarda en un archivo todo lo que el reloj escribe por el puerto serie |
| [`tools/audiodump_to_wav.py`](tools/audiodump_to_wav.py) | Convierte el volcado de audio del reloj (líneas `AD:`) en archivos WAV |
| [`tools/prepare_dataset.py`](tools/prepare_dataset.py) | Corta audio en clips de 1 s con el nombre que espera Edge Impulse |
| [`tools/analyze_session.py`](tools/analyze_session.py) | Resume una sesion de prueba del reloj: ventanas por clase y alertas por minuto (para comparar modelos) |
| [`tools/make_reference.py`](tools/make_reference.py) | Une los audios de la lista en un solo WAV de referencia (ejemplo de lista: [`docs/referencia-ejemplo.txt`](docs/referencia-ejemplo.txt)) |
| [`.claude/skills/retrain-sound-model/SKILL.md`](.claude/skills/retrain-sound-model/SKILL.md) | Guia paso a paso para reentrenar el modelo (skill de Claude Code) |
| [`tools/exp5/`](tools/exp5/README.md) | Scripts de un solo uso del experimento 5 (repetidos, umbrales, comparar sesiones) |
| [`data/RESULTADOS.md`](data/RESULTADOS.md), [`data/SESIONES.md`](data/SESIONES.md), [`data/PLAN-GRABACION.md`](data/PLAN-GRABACION.md) | Historial: resultados de los experimentos 1 a 5, sesiones grabadas y reparto de los datos |
| [`ATRIBUCIONES.md`](ATRIBUCIONES.md), [`atribuciones-fsd50k.csv`](atribuciones-fsd50k.csv) | Licencias y autores de los audios |
| `data/` (el resto) | Grabaciones y clips locales. **No se sube a git** (`.gitignore`) |

## Flujo de trabajo

La guia completa, con todos los pasos, la linea base y los criterios de aceptacion, esta en el skill
[`retrain-sound-model`](.claude/skills/retrain-sound-model/SKILL.md). Resumen:

1. **Recolectar** con el reloj: se activa el volcado de audio en el firmware (`AUDIO_DIAG_DUMP` en
   `audio_diag.h`), se conecta el reloj y se guarda el puerto con `capture_serial.py`.
2. **Convertir** el volcado a WAV con `audiodump_to_wav.py`.
3. **Etiquetar** según las reglas de `docs/etiquetado-de-audio.md`. El nombre que pone el volcado es
   lo que el modelo *creyó*, no la verdad: la clase la decide quien escucha (o la sesión pura).
4. **Preparar** los clips con `prepare_dataset.py` (1 s, mono, 16 kHz, nombre
   `<clase>.<fuente>.<número>.wav`, entrenamiento o prueba por fuente).
5. **Subir** a Edge Impulse (proyecto id 1176469), entrenar y evaluar con
   grabaciones que el modelo no vio.
6. **Exportar** la biblioteca de Edge Impulse y reemplazar `smartwatch_project/components/ei_model`.
   Si cambian las clases, actualizar el firmware (ver abajo) y probar en el reloj.

## Qué comparte con el firmware (el "contrato")

Estas son las únicas cosas que conectan los dos proyectos. Si cambia alguna, hay que tocar los dos.

- **Formato del volcado de audio.** El firmware (`smartwatch_project/main/audio_diag.c`) imprime por
  el puerto serie: `AD:BEGIN <id> <frecuencia> <muestras> <etiqueta> <confianza>`, luego líneas
  `AD:<base64>` de 96 bytes y por último `AD:END <id>`. El audio es PCM de 16 bits, mono, 16 kHz,
  little-endian. `audiodump_to_wav.py` lo interpreta.
- **El modelo.** La biblioteca exportada por Edge Impulse vive en
  `smartwatch_project/components/ei_model`. Espera audio de 16 kHz y ventanas de 1 s (hoy).
- **Las clases.** Las etiquetas del modelo deben existir en el firmware: las de alerta
  (`ambulance`, `baby-crying`, `fire`) están en `alert_catalog.c`; el resto (`speech`, `noise`) no son
  alertas y el firmware las ignora.
- **La lógica de alertas.** El simulador `tools/eval_model/sim_alerts.c` compila tal cual
  `alert_module.c` y `alert_catalog.c` del firmware, para contar cuándo vibraría el reloj. El umbral para
  vibrar de cada clase (`vibrate_pct` en `alert_catalog.c`) está ajustado para el modelo cargado: si cambia
  el modelo, hay que volver a medirlo.

## Reglas para no mezclar los proyectos

- Nada de `audio-lab` incluye ni depende de código del firmware, salvo el contrato de arriba.
- El firmware no depende de nada de esta carpeta para compilar.
- Los datos de audio no van a git (son pesados y tienen licencias distintas). Edge Impulse guarda el
  conjunto de datos; aquí solo se versiona código y documentación.
- Antes de usar audio descargado de internet o de un conjunto público, se revisa su licencia.

## Separarlo en su propio repositorio

Cuando llegue el momento, esta carpeta se puede pasar a un repositorio nuevo conservando su historial:

```bash
git subtree split --prefix=audio-lab -b audio-lab-solo
```

Eso crea una rama con solo los commits de `audio-lab/`, lista para subirla a un repositorio nuevo.
Después se borra la carpeta del firmware y se deja un enlace al nuevo repositorio.
