// Pasa la salida de eval_model por la logica de alertas del firmware (alert_module.c y
// alert_catalog.c, compilados tal cual desde smartwatch_project/main), para contar cuando vibraria.
//
// Uso: sim_alerts <salida_eval.csv> <salida.csv> [paso_ms] [clase=pct ...]
//   salida_eval.csv: la de eval_model (archivo, inicio_ms y una columna por clase).
//   salida.csv: archivo, inicio_ms y el nivel de cada clase (0 NONE, 1 LOW, 2 MEDIUM, 3 HIGH).
//   paso_ms: cada cuanto clasifica el reloj cuando hay sonido (por defecto 2000; el log de
//   referencia da 2050). De las ventanas de eval_model (cada 500 ms) se toma la primera que
//   empieza en o despues del momento siguiente.
//   clase=pct: umbral para vibrar de esa clase (por ejemplo ambulance=60). Sin el, se usa el del
//   catalogo del firmware, que esta ajustado para el modelo cargado en el reloj.
// Como alert_dispatcher, cada ventana entrega la puntuacion de todas las clases; el reloj vibra
// si una clase del catalogo llega a MEDIUM o HIGH. Cada archivo empieza con alert_module limpio.
// No hay umbral de volumen: se clasifica todo, tambien el silencio.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "alert_catalog.h"
#include "alert_module.h"

#define MAX_LABELS 16
#define MAX_LINE   4096

static int vibrate_pct_for(const char *label, int argc, char **argv)
{
    size_t n = strlen(label);
    for (int i = 4; i < argc; i++) {
        if (strncmp(argv[i], label, n) == 0 && argv[i][n] == '=') return atoi(argv[i] + n + 1);
    }
    int idx = alert_catalog_index_of(label);
    return (idx >= 0) ? alert_catalog_get((size_t)idx)->vibrate_pct : ALERT_DEFAULT_VIBRATE_PCT;
}

int main(int argc, char **argv)
{
    if (argc < 3) {
        fprintf(stderr, "Uso: %s <salida_eval.csv> <salida.csv> [paso_ms] [clase=pct ...]\n", argv[0]);
        return 2;
    }
    long step = (argc >= 4) ? atol(argv[3]) : 2000;
    if (step <= 0) { fprintf(stderr, "paso_ms debe ser positivo\n"); return 2; }

    FILE *in = fopen(argv[1], "r");
    if (!in) { fprintf(stderr, "No se pudo abrir %s\n", argv[1]); return 2; }
    FILE *out = fopen(argv[2], "w");
    if (!out) { fprintf(stderr, "No se pudo crear %s\n", argv[2]); return 2; }

    static char line[MAX_LINE];
    char labels[MAX_LABELS][32];
    int n_labels = 0;

    if (!fgets(line, sizeof(line), in)) { fprintf(stderr, "CSV vacio\n"); return 2; }
    line[strcspn(line, "\r\n")] = 0;
    strtok(line, ",");          // archivo
    strtok(NULL, ",");          // inicio_ms
    for (char *t = strtok(NULL, ","); t && n_labels < MAX_LABELS; t = strtok(NULL, ",")) {
        strncpy(labels[n_labels], t, sizeof(labels[0]) - 1);
        labels[n_labels][sizeof(labels[0]) - 1] = 0;
        n_labels++;
    }
    int pct[MAX_LABELS];
    for (int i = 0; i < n_labels; i++) {
        pct[i] = vibrate_pct_for(labels[i], argc, argv);
        fprintf(stderr, "umbral %s: %d %%\n", labels[i], pct[i]);
    }
    fprintf(out, "archivo,inicio_ms");
    for (int i = 0; i < n_labels; i++) fprintf(out, ",%s", labels[i]);
    fprintf(out, "\n");

    char current[MAX_LINE] = "";
    long next_ms = 0;
    size_t rows = 0, used = 0;
    while (fgets(line, sizeof(line), in)) {
        line[strcspn(line, "\r\n")] = 0;
        if (!line[0]) continue;
        char *file = strtok(line, ",");
        char *start = strtok(NULL, ",");
        if (!file || !start) continue;
        rows++;
        if (strcmp(file, current) != 0) {   // archivo nuevo: el reloj empieza sin historia
            strncpy(current, file, sizeof(current) - 1);
            alert_module_init();
            next_ms = 0;
        }
        long start_ms = atol(start);
        if (start_ms < next_ms) continue;
        next_ms = start_ms + step;
        used++;

        fprintf(out, "%s,%ld", file, start_ms);
        for (int i = 0; i < n_labels; i++) {
            char *v = strtok(NULL, ",");
            float score = v ? (float)atof(v) : 0.0f;
            alert_level_t lvl = alert_module_add_sample(labels[i], score, (uint32_t)start_ms, pct[i]);
            fprintf(out, ",%d", (int)lvl);
        }
        fprintf(out, "\n");
    }
    fclose(in);
    fclose(out);
    fprintf(stderr, "listo: %zu ventanas leidas, %zu usadas (una cada %ld ms)\n", rows, used, step);
    return 0;
}
