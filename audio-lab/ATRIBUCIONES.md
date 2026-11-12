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
