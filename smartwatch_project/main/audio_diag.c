#include "audio_diag.h"
#include "audio_stats.h"
#include "base64_encode.h"
#include "alert_catalog.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "esp_timer.h"

#if AUDIO_DIAG_CONTINUOUS
#include "audio_preroll.h"
#include "driver/usb_serial_jtag.h"
#include "freertos/message_buffer.h"
#endif

#if AUDIO_DIAG_CONTINUOUS && AUDIO_DIAG_DUMP
#error "audio_diag: activar solo uno de AUDIO_DIAG_CONTINUOUS y AUDIO_DIAG_DUMP"
#endif

static const char *TAG = "audio_diag";

#define SAMPLE_RATE_HZ      16000
#define DUMP_MAX_SAMPLES    16000                 // 1 s: lo que clasifica el modelo
#define DUMP_LINE_BYTES     96                    // multiplo de 3: cada linea se decodifica sola
#define DUMP_LINE_CHARS     BASE64_ENCODED_SIZE(DUMP_LINE_BYTES)

#if AUDIO_DIAG_DUMP
static int16_t *dump_buf;
static volatile bool dump_busy;        // true desde que se copia la ventana hasta que se imprime
static char dump_label[32];
static float dump_confidence;
static int dump_samples;
static int dump_id;
static int64_t last_dump_us;
static TaskHandle_t dump_task_handle;

static void dump_task(void *arg)
{
    char line[DUMP_LINE_CHARS];
    while (1) {
        ulTaskNotifyTake(pdTRUE, portMAX_DELAY);

        // Todas las lineas llevan el prefijo "AD:" para separarlas del resto del log.
        printf("AD:BEGIN %d %d %d %s %.3f\n", dump_id, SAMPLE_RATE_HZ, dump_samples, dump_label,
               (double)dump_confidence);
        const uint8_t *bytes = (const uint8_t *)dump_buf;
        size_t total = (size_t)dump_samples * sizeof(int16_t);
        for (size_t off = 0; off < total; off += DUMP_LINE_BYTES) {
            size_t chunk = (total - off < DUMP_LINE_BYTES) ? (total - off) : DUMP_LINE_BYTES;
            base64_encode(bytes + off, chunk, line);
            printf("AD:%s\n", line);
            vTaskDelay(1);   // deja pasar al resto de tareas (y su log) entre linea y linea
        }
        printf("AD:END %d\n", dump_id);
        dump_busy = false;
    }
}
#endif

#if AUDIO_DIAG_CONTINUOUS
// Audio seguido: ~43 KB/s en base64. printf no sirve, porque tambien escribe en la UART a 115200
// (~11 KB/s); se usa directamente el USB.
#define STREAM_QUEUED_CHUNKS   10                 // ~600 ms de margen
#define USB_TX_BUFFER_BYTES    8192

typedef struct {
    uint32_t seq;                                 // numera tambien los perdidos: el PC ve el hueco
    int16_t samples[AUDIO_CHUNK_SAMPLES];
} stream_chunk_t;

static MessageBufferHandle_t stream_buf;

static void stream_task(void *arg)
{
    static stream_chunk_t chunk;
    static char line[16 + BASE64_ENCODED_SIZE(sizeof(chunk.samples)) + 1];
    while (1) {
        if (xMessageBufferReceive(stream_buf, &chunk, sizeof(chunk), portMAX_DELAY) != sizeof(chunk)) {
            continue;
        }
        // Una linea por chunk: "AC:<numero> <base64>".
        int len = snprintf(line, 16, "AC:%lu ", (unsigned long)chunk.seq);
        len += (int)base64_encode((const uint8_t *)chunk.samples, sizeof(chunk.samples), line + len);
        line[len++] = '\n';
        usb_serial_jtag_write_bytes(line, (size_t)len, pdMS_TO_TICKS(200));
    }
}

static void stream_start(void)
{
    usb_serial_jtag_driver_config_t cfg = {
        .tx_buffer_size = USB_TX_BUFFER_BYTES,
        .rx_buffer_size = 256,
    };
    // Cada mensaje ocupa ademas 4 bytes con su longitud.
    MessageBufferHandle_t buf = xMessageBufferCreate(STREAM_QUEUED_CHUNKS * (sizeof(stream_chunk_t) + 4));
    if (buf == NULL || usb_serial_jtag_driver_install(&cfg) != ESP_OK) {
        ESP_LOGE(TAG, "no se pudo iniciar el audio seguido");
        return;
    }
    ESP_LOGW(TAG, "audio seguido por USB activo: se apaga el log");
    vTaskDelay(pdMS_TO_TICKS(100));
    esp_log_level_set("*", ESP_LOG_NONE);         // el log se mezclaria con las lineas de audio
    stream_buf = buf;                             // antes de crear la tarea, que lo usa al empezar
    xTaskCreate(stream_task, "audio_stream", 4096, NULL, 3, NULL);
}
#endif

void audio_diag_on_chunk(const int16_t *samples, int n)
{
#if AUDIO_DIAG_CONTINUOUS
    static stream_chunk_t chunk;                  // solo la usa la tarea de captura
    static uint32_t seq;
    if (stream_buf == NULL || n != AUDIO_CHUNK_SAMPLES) return;
    chunk.seq = seq++;
    memcpy(chunk.samples, samples, sizeof(chunk.samples));
    xMessageBufferSend(stream_buf, &chunk, sizeof(chunk), 0);
#else
    (void)samples;
    (void)n;
#endif
}

void audio_diag_init(void)
{
#if AUDIO_DIAG_CONTINUOUS
    stream_start();
#endif
#if AUDIO_DIAG_DUMP
    dump_buf = (int16_t *)malloc(DUMP_MAX_SAMPLES * sizeof(int16_t));
    if (dump_buf == NULL) {
        ESP_LOGW(TAG, "sin memoria para el volcado de audio: solo estadisticas");
        return;
    }
    xTaskCreate(dump_task, "audio_dump", 4096, NULL, 1, &dump_task_handle);
    ESP_LOGI(TAG, "volcado de audio activo (una ventana cada %d s)", AUDIO_DIAG_DUMP_INTERVAL_MS / 1000);
#endif
}

void audio_diag_on_window(const int16_t *samples, int n, const ei_wrapper_result_t *result)
{
    audio_stats_t st;
    audio_stats_compute(samples, n, &st);

    const char *best = "?";
    float best_conf = 0.0f;
    if (result != NULL && result->count > 0) {
        best = result->classifications[result->best_index].label;
        best_conf = result->classifications[result->best_index].confidence;
    }
    ESP_LOGI(TAG, "ventana: pico=%d rms=%d saturadas=%d (%d%%) -> %s %.2f", st.peak, st.rms,
             st.clipped, n > 0 ? (st.clipped * 100) / n : 0, best, (double)best_conf);

#if AUDIO_DIAG_DUMP
#if AUDIO_DIAG_DUMP_ONLY_ALERTS
    // Solo las ventanas que el modelo clasifica como una clase del catalogo de alertas.
    if (alert_catalog_index_of(best) < 0) {
        return;
    }
#endif
    int64_t now = esp_timer_get_time();
    if (dump_buf == NULL || dump_busy || n <= 0 ||
        (now - last_dump_us) < (int64_t)AUDIO_DIAG_DUMP_INTERVAL_MS * 1000) {
        return;
    }
    last_dump_us = now;
    dump_samples = (n < DUMP_MAX_SAMPLES) ? n : DUMP_MAX_SAMPLES;
    memcpy(dump_buf, samples, (size_t)dump_samples * sizeof(int16_t));
    strncpy(dump_label, best, sizeof(dump_label) - 1);
    dump_label[sizeof(dump_label) - 1] = '\0';
    dump_confidence = best_conf;
    dump_id++;
    dump_busy = true;
    xTaskNotifyGive(dump_task_handle);
#endif
}
