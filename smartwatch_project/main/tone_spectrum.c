#include "tone_spectrum.h"
#include <math.h>
#include <stdbool.h>
#include <string.h>

#define N            TONE_FRAME_SAMPLES
#define FIRST_BIN    16                  // 500 Hz: por debajo hay sobre todo ruido y el motor
#define PROMINENCE   TONE_DB(12)         // cuanto destaca el tono sobre la mediana de las bandas
#define MIN_LEVEL    (23 * 256 + 90)     // nivel minimo del tono: descarta el ruido del microfono

static int16_t hann[N];
static int16_t cos_q15[N / 2], sin_q15[N / 2];
static uint16_t reversed[N];

void tone_spectrum_init(void)
{
    const float step = 6.2831853f / N;
    for (int i = 0; i < N; i++) {
        hann[i] = (int16_t)lroundf(32767.0f * 0.5f * (1.0f - cosf(step * i)));
        uint16_t r = 0;
        for (int b = 1, v = i; b < N; b <<= 1, v >>= 1) r = (uint16_t)((r << 1) | (v & 1));
        reversed[i] = r;
    }
    for (int i = 0; i < N / 2; i++) {
        cos_q15[i] = (int16_t)lroundf(32767.0f * cosf(step * i));
        sin_q15[i] = (int16_t)lroundf(32767.0f * sinf(step * i));
    }
}

static inline int32_t mul_q15(int32_t a, int16_t b)
{
    return (int32_t)(((int64_t)a * b) >> 15);
}

// FFT base 2. La entrada es de 16 bits y crece como mucho 512 veces: cabe en 32 bits sin escalar.
static void fft(int32_t *re, int32_t *im)
{
    for (int len = 2; len <= N; len <<= 1) {
        int half = len / 2, stride = N / len;
        for (int base = 0; base < N; base += len) {
            for (int k = 0; k < half; k++) {
                int a = base + k, b = a + half;
                int16_t c = cos_q15[k * stride], s = sin_q15[k * stride];
                int32_t tr = mul_q15(re[b], c) + mul_q15(im[b], s);
                int32_t ti = mul_q15(im[b], c) - mul_q15(re[b], s);
                re[b] = re[a] - tr;
                im[b] = im[a] - ti;
                re[a] += tr;
                im[a] += ti;
            }
        }
    }
}

// log2(v) en 1/256, con interpolacion lineal entre potencias de 2 (error menor de 0.3 dB).
static int16_t log2_q8(uint64_t v)
{
    if (v == 0) return 0;
    int e = 63 - __builtin_clzll(v);
    uint32_t frac = (uint32_t)((e >= 8 ? v >> (e - 8) : v << (8 - e)) & 0xFF);
    return (int16_t)(e * 256 + (int)frac);
}

// Mediana de las bandas por conteo: los niveles caben en 64 octavas de 32 pasos.
static int median_level(const int16_t *level)
{
    static uint8_t count[64 * 32];
    memset(count, 0, sizeof(count));
    int n = 0;
    for (int i = FIRST_BIN; i < TONE_BINS - 1; i++, n++) count[level[i] >> 3]++;
    int seen = 0, v = 0;
    while ((seen += count[v]) <= n / 2) v++;
    return v << 3;
}

void tone_spectrum_analyze(const int16_t *samples, tone_frame_t *out)
{
    static int32_t re[N], im[N];
    for (int i = 0; i < N; i++) {
        re[reversed[i]] = ((int32_t)samples[i] * hann[i]) >> 15;
    }
    memset(im, 0, sizeof(im));
    fft(re, im);

    int peak = FIRST_BIN;
    for (int i = 0; i < TONE_BINS; i++) {
        out->level[i] = log2_q8((uint64_t)((int64_t)re[i] * re[i]) + (uint64_t)((int64_t)im[i] * im[i]));
        if (i >= FIRST_BIN && i < TONE_BINS - 1 && out->level[i] > out->level[peak]) peak = i;
    }
    bool clear = out->level[peak] >= MIN_LEVEL &&
                 out->level[peak] - median_level(out->level) >= PROMINENCE;
    out->tone = clear ? peak : TONE_NONE;
}
