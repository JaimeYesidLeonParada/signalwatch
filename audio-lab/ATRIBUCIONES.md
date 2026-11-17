# Atribuciones y licencias de los datos

El proyecto es open source y apunta a ayudar a personas con discapacidad auditiva. Regla: solo se
entrena con datos **CC0, dominio publico o CC-BY** (se atribuye). No se usan CC-BY-SA ni NC
(no comercial). Los audios no van a git; aqui solo se anota de donde salieron.

Estado: lo marcado "sin verificar" se dedujo del nombre o de una ficha incompleta; confirmar en la
ficha original antes de publicar el modelo.

## En uso

### People's Speech (MLCommons) - voz en ingles, clase `speech`
- Enlace: https://huggingface.co/datasets/MLCommons/peoples_speech
- Configuracion usada: `clean` (la ficha la llama `cc-by-clean`). Licencia CC-BY: **deducida del
  nombre**, la ficha no lo dice en una frase (sin verificar). La ficha cita CC-BY 4.0, pero las
  etiquetas de metadatos muestran 2.0/2.5/3.0.
- NO usar `clean_sa` ni `dirty_sa` (CC-BY-SA).
- Cita pedida: arXiv 2111.09344.
- Descarga: `tools/fetch_hf_speech.py` (150 clips de 150 grabaciones, en `data/hf/`, no va a git).

### FLEURS (Google) - voz en espanol latinoamericano, clase `speech`
- Enlace: https://huggingface.co/datasets/google/fleurs , configuracion `es_419`, split `train`.
- Licencia CC-BY-4.0 (etiqueta de la ficha). 150 clips (27 min) en `data/hf/google_fleurs-es_419/`.
- El dataset no da identificador de hablante: no se sabe que clips son de la misma persona.

### Alarmas de la sesion de referencia (Freesound, NO se entrenan) - descargadas 2026-11-17
Licencia CC0 segun el buscador; **confirmar en la ficha de cada sonido** (sin verificar). Carpeta `data/referencia/alarmas/`.

| Archivo | Clase | Enlace | Nivel (media / pico) |
|---|---|---|---|
| 321712__eguaus__baby-crying | baby-crying | https://freesound.org/people/eguaus/sounds/321712/ | -23.6 / -3.2 dB |
| 185575__ciccarelli__crying-baby | baby-crying | https://freesound.org/people/ciccarelli/sounds/185575/ | -25.6 / -3.0 dB |
| 445344__stereobrother__ambulance-siren | ambulance | https://freesound.org/people/stereobrother/sounds/445344/ | -22.7 / -4.4 dB |
| 469363__brunoboselli__distant-ambulance-siren | ambulance (lejana) | https://freesound.org/people/brunoboselli/sounds/469363/ | -25.5 / -6.0 dB |
| 369848__splicesound__smoke-detector-alarm-close-perspective | fire | https://freesound.org/people/SpliceSound/sounds/369848/ | -16.8 / -7.7 dB |
| 369847__splicesound__smoke-detector-alarm-distant-neighboring-room-perspective | fire (otra habitacion) | https://freesound.org/people/SpliceSound/sounds/369847/ | -45.1 / -32.5 dB |

### Musica y ruidos de la referencia (FSD50K, split `eval`, NO se entrenan) - descargados 2026-11-17
Fuente: https://huggingface.co/datasets/Fhrozen/FSD50k (copia de https://zenodo.org/records/4060432).
Licencia por clip tomada de `eval_clips_info_FSD50K.json`: solo CC0 y CC-BY (los CC-BY-NC y Sampling+ se descartaron).
61 clips: 45 de musica (instrumental, ~10 min) y 16 de ruidos (~5 min) en `data/referencia/musica` y `ruidos`.
La lista completa con titulo, autor y enlace de cada clip esta en
`data/referencia/referencia-fsd50k-atribuciones.csv` (para publicar el modelo, citar a los autores CC-BY).
Se quito el clip 128867 ("Microwave_usage", etiquetado Music por error). Cita: Fonseca et al., FSD50K, arXiv 2010.00475.

## Candidato para entrenar alarmas: FSD50K (Hugging Face `Fhrozen/FSD50k`)
Clips de Freesound con licencia por clip (CC0, CC-BY, **CC-BY-NC y Sampling+**). Hay que filtrar con
`dev_clips_info_FSD50K.json` y usar solo CC0 y CC-BY. Ficha: https://zenodo.org/records/4060432.
No descargado; pedir permiso (pesa varios GB). Sin verificar que incluya todas nuestras clases.

## Otros candidatos para voz en espanol (no se han descargado)

| Dataset | Licencia | Notas |
|---|---|---|
| google/fleurs (`es_419`, espanol latinoamericano) | CC-BY-4.0 (etiqueta de la ficha) | ~2.800 ejemplos de entrenamiento, 16 kHz, ~2.9 GB (de un resumen, sin verificar) |
| facebook/multilingual_librispeech (espanol) | CC-BY-4.0 (etiqueta de la ficha) | ~918 h de entrenamiento (sin verificar); lecturas de libros |
| Common Voice espanol | **sin verificar** | Desde octubre 2025 solo via Mozilla Data Collective; licencia y acceso por confirmar |

## Descartados

- OpenSLR SLR61 (Argentina), SLR71 (Chile), SLR72 (**Colombia**): CC-BY-SA 4.0 (obliga a compartir
  igual). Si algun dia se decide aceptar CC-BY-SA, SLR72 es la unica voz colombiana encontrada.
- Cualquier dataset con licencia NC (no comercial), incluidos muchos de sonidos ambientales.
