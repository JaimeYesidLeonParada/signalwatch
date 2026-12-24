#!/usr/bin/env python3
"""Graba en un WAV todo el sonido que oye el reloj, seguido y sin huecos.

El reloj debe tener el firmware con AUDIO_DIAG_CONTINUOUS en 1 (main/audio_diag.h).

    python audio-lab/tools/record_audio.py COM17 salida.wav        # Ctrl+C para parar

Muestra el tiempo grabado, el volumen y los trozos perdidos (que se rellenan con silencio para no
descuadrar el tiempo). Antes hay que CERRAR el monitor de ESP-IDF. Necesita pyserial, que ya viene
en el entorno de ESP-IDF.
"""
import array
import base64
import binascii
import os
import re
import sys
import time
import wave

RATE = 16000
CHUNK = 1000                       # muestras por linea (AUDIO_CHUNK_SAMPLES)
LINE = re.compile(rb"AC:(\d+) ([A-Za-z0-9+/=]+)\s*$")
WARMUP_S = 1.0                     # al abrir llegan restos viejos acumulados: se descartan
MAX_GAP = 160                      # mas de 10 s de salto: el reloj se reinicio, no es un hueco


class Recorder:
    """Convierte las lineas del reloj en muestras y las escribe en el WAV."""

    def __init__(self, out):
        self.out, self.next_seq = out, None
        self.chunks = self.lost = self.bad = self.restarts = 0
        self.peak = 0

    def feed(self, raw):
        m = LINE.search(raw)
        if not m:
            self.bad += raw.startswith(b"AC:")
            return
        try:
            data = base64.b64decode(m[2], validate=True)
        except (binascii.Error, ValueError):
            data = b""
        if len(data) != CHUNK * 2:
            self.bad += 1          # linea cortada: el siguiente numero la cuenta como perdida
            return
        seq = int(m[1])
        if self.next_seq is not None and seq != self.next_seq:
            gap = seq - self.next_seq
            if 0 < gap <= MAX_GAP:
                self.lost += gap
                self.out.writeframes(bytes(CHUNK * 2 * gap))
                self.chunks += gap
            else:
                self.restarts += 1
        self.next_seq = seq + 1
        self.out.writeframes(data)
        self.chunks += 1
        self.peak = max(self.peak, max(abs(v) for v in array.array("h", data)))

    @property
    def seconds(self):
        return self.chunks * CHUNK / RATE


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    port, path = sys.argv[1:]
    if os.path.exists(path):
        print(f"{path} ya existe: usa otro nombre para no borrar esa grabacion.")
        return 1

    import serial
    ser = serial.Serial()
    ser.port, ser.baudrate, ser.timeout = port, 115200, 0.2
    ser.dtr = ser.rts = False      # abrirlos puede reiniciar el reloj
    try:
        ser.open()
    except serial.SerialException as e:
        print(f"No se pudo abrir {port}: {e}\nCierra el monitor de ESP-IDF y prueba otra vez.")
        return 1

    with wave.open(path, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        rec, pending = Recorder(out), b""
        started = shown = time.time()
        print(f"Grabando en {path}. Ctrl+C para parar.")
        try:
            while True:
                pending += ser.read(max(1, ser.in_waiting))
                *lines, pending = pending.split(b"\n")
                for raw in lines:
                    if time.time() - started > WARMUP_S:
                        rec.feed(raw)
                now = time.time()
                if now - shown >= 0.5:
                    if rec.chunks:
                        bar = "#" * min(30, rec.peak * 30 // 32768)
                        print(f"\r{rec.seconds:6.1f} s  volumen [{bar:30}]  perdidos: {rec.lost}  ", end="", flush=True)
                    elif now - started > 10:
                        print("\rNo llega audio. Reinicia el reloj, y revisa que tenga el firmware de grabacion.", end="", flush=True)
                    rec.peak, shown = 0, now
        except KeyboardInterrupt:
            pass
        except serial.SerialException as e:
            print(f"\nSe corto la conexion: {e}")
        finally:
            ser.close()
    if not rec.chunks:
        os.remove(path)
        print("\nNo llego audio: no se guardo ningun archivo.")
        return 1
    total = rec.chunks
    print(f"\n{rec.seconds:.1f} s guardados en {path}. Perdidos: {rec.lost} de {total} trozos ({100 * rec.lost / total:.1f} %)."
          + (f" Lineas danadas: {rec.bad}." if rec.bad else "")
          + (f" OJO: el reloj se reinicio {rec.restarts} vez/veces." if rec.restarts else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
