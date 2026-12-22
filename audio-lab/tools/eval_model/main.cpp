// Corre un modelo exportado de Edge Impulse (biblioteca C++) sobre archivos WAV en el PC.
// Usa el mismo SDK y el mismo MFCC que el firmware, para medir por fuente sin subir nada.
//
// Uso: eval_model <lista.txt> <salida.csv>
//   lista.txt: una ruta de WAV por linea (16 kHz, mono, 16 bits).
//   salida.csv: archivo, inicio_ms y la puntuacion de cada clase.
// Un WAV de 1 s da una fila. Uno mas largo se recorre en ventanas de 1 s cada 0,5 s
// (como el impulse); si es mas corto se rellena con ceros.
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

#include "edge-impulse-sdk/classifier/ei_run_classifier.h"

static const int16_t *g_window = nullptr;

static int get_data(size_t offset, size_t length, float *out) {
    for (size_t i = 0; i < length; i++) {
        out[i] = (float)g_window[offset + i];  // igual que ei_wrapper.cpp del firmware
    }
    return 0;
}

static uint32_t le32(const unsigned char *p) { return p[0] | (p[1] << 8) | (p[2] << 16) | ((uint32_t)p[3] << 24); }
static uint16_t le16(const unsigned char *p) { return (uint16_t)(p[0] | (p[1] << 8)); }

static bool read_wav(const std::string &path, std::vector<int16_t> &out, std::string &err) {
    std::ifstream f(path, std::ios::binary);
    if (!f) { err = "no se pudo abrir"; return false; }
    std::vector<unsigned char> b((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    if (b.size() < 12 || memcmp(b.data(), "RIFF", 4) || memcmp(b.data() + 8, "WAVE", 4)) { err = "no es WAV"; return false; }
    bool fmt_ok = false;
    size_t pos = 12;
    while (pos + 8 <= b.size()) {
        uint32_t size = le32(&b[pos + 4]);
        const unsigned char *body = &b[pos + 8];
        if (pos + 8 + size > b.size()) size = (uint32_t)(b.size() - pos - 8);
        if (!memcmp(&b[pos], "fmt ", 4) && size >= 16) {
            if (le16(body) != 1 || le16(body + 2) != 1 || le32(body + 4) != EI_CLASSIFIER_FREQUENCY || le16(body + 14) != 16) {
                err = "formato distinto de PCM 16 bits mono a la frecuencia del modelo";
                return false;
            }
            fmt_ok = true;
        } else if (!memcmp(&b[pos], "data", 4)) {
            if (!fmt_ok) { err = "data antes de fmt"; return false; }
            out.resize(size / 2);
            memcpy(out.data(), body, out.size() * 2);
            return true;
        }
        pos += 8 + size + (size & 1);
    }
    err = "sin bloque data";
    return false;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Uso: %s <lista.txt> <salida.csv>\n", argv[0]);
        return 2;
    }
    std::ifstream list(argv[1]);
    if (!list) { fprintf(stderr, "No se pudo abrir %s\n", argv[1]); return 2; }
    FILE *csv = fopen(argv[2], "w");
    if (!csv) { fprintf(stderr, "No se pudo crear %s\n", argv[2]); return 2; }

    fprintf(csv, "archivo,inicio_ms");
    for (size_t i = 0; i < EI_CLASSIFIER_LABEL_COUNT; i++) fprintf(csv, ",%s", ei_classifier_inferencing_categories[i]);
    fprintf(csv, "\n");

    const size_t win = EI_CLASSIFIER_RAW_SAMPLE_COUNT;
    const size_t stride = win / 2;
    std::vector<int16_t> audio, padded(win);
    std::string line, err;
    size_t files = 0, rows = 0, failed = 0;
    while (std::getline(list, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        if (!read_wav(line, audio, err)) {
            fprintf(stderr, "ERROR %s: %s\n", line.c_str(), err.c_str());
            failed++;
            continue;
        }
        size_t starts = audio.size() <= win ? 1 : 1 + (audio.size() - win) / stride;
        for (size_t s = 0; s < starts; s++) {
            size_t begin = s * stride;
            std::fill(padded.begin(), padded.end(), 0);
            size_t n = std::min(win, audio.size() - begin);
            std::copy(audio.begin() + begin, audio.begin() + begin + n, padded.begin());
            g_window = padded.data();

            signal_t signal;
            signal.total_length = win;
            signal.get_data = &get_data;
            ei_impulse_result_t result = {0};
            EI_IMPULSE_ERROR r = run_classifier(&signal, &result, false);
            if (r != EI_IMPULSE_OK) {
                fprintf(stderr, "ERROR %s: run_classifier %d\n", line.c_str(), (int)r);
                failed++;
                break;
            }
            fprintf(csv, "%s,%zu", line.c_str(), begin * 1000 / EI_CLASSIFIER_FREQUENCY);
            for (size_t i = 0; i < EI_CLASSIFIER_LABEL_COUNT; i++) fprintf(csv, ",%.5f", result.classification[i].value);
            fprintf(csv, "\n");
            rows++;
        }
        if (++files % 500 == 0) fprintf(stderr, "%zu archivos\n", files);
    }
    fclose(csv);
    fprintf(stderr, "listo: %zu archivos, %zu filas, %zu con error\n", files, rows, failed);
    return failed ? 1 : 0;
}
