from pathlib import Path
import sys

import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import scipy.io.wavfile as wav


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
sys.path.insert(0, str(ROOT_DIR))

from analise_fft import estimar_frequencia_ruido


INPUT = BASE_DIR / "Sound_Ruido_02.wav"
OUTPUT_WAV = BASE_DIR / "Sound_Filtrado_IIR.wav"
OUTPUT_PNG = BASE_DIR / "filtro_iir_resultados.png"

NOISE_FREQ = estimar_frequencia_ruido(INPUT)
STOP_BW = 2000.0          # Hz, faixa usada para rejeitar o tom
ATTEN_DB = 50.0           # dB, atenuacao minima na rejeicao
PASS_RIPPLE_DB = 1.0      # dB
TRANSITION_WIDTH = 500.0  # Hz


def compute_spectra(original, filtered, fs, nperseg=65536):
    # Welch usa todo o audio e a janela Hann reduz o vazamento espectral.
    def welch_spectrum(sig):
        if sig.ndim > 1:
            sig = sig.mean(axis=1)
        freqs, power = signal.welch(
            sig.astype(np.float64),
            fs=fs,
            window="hann",
            nperseg=min(nperseg, len(sig)),
            scaling="spectrum",
        )
        return freqs, power

    freqs, original_power = welch_spectrum(original)
    _, filtered_power = welch_spectrum(filtered)

    # Uma referencia comum permite comparar diretamente antes e depois.
    reference = np.max(original_power) + 1e-30
    original_db = 10 * np.log10(original_power / reference + 1e-30)
    filtered_db = 10 * np.log10(filtered_power / reference + 1e-30)
    return freqs, original_db, filtered_db


fs, data = wav.read(INPUT)
audio = data.astype(np.float64)
nyq = fs / 2

stop_low = NOISE_FREQ - STOP_BW / 2
stop_high = NOISE_FREQ + STOP_BW / 2
pass_low = max(1.0, stop_low - TRANSITION_WIDTH)
pass_high = min(nyq - 1.0, stop_high + TRANSITION_WIDTH)

order, wn = signal.buttord(
    wp=[pass_low, pass_high],
    ws=[stop_low, stop_high],
    gpass=PASS_RIPPLE_DB,
    gstop=ATTEN_DB,
    fs=fs,
)
# SOS evita problemas numericos em filtros IIR de ordem elevada.
sos = signal.butter(order, wn, btype="bandstop", output="sos", fs=fs)

print(f"Ordem do prototipo Butterworth: {order}")
print(f"Frequencia de ruido estimada pela FFT: {NOISE_FREQ:.2f} Hz")
print(f"Faixa de rejeicao: {stop_low:.0f} - {stop_high:.0f} Hz")
print(f"Largura de transicao: {TRANSITION_WIDTH:.0f} Hz")

w, H = signal.sosfreqz(sos, worN=8192, fs=fs)
H_db = 20 * np.log10(np.maximum(np.abs(H), 1e-12))
# A filtragem para frente e para tras eleva a magnitude ao quadrado.
H_db_eff = 2 * H_db
stop_mask = (w >= stop_low) & (w <= stop_high)
stop_atten = -np.max(H_db[stop_mask])
stop_atten_eff = -np.max(H_db_eff[stop_mask])
print(f"Atenuacao minima do filtro na rejeicao: {stop_atten:.1f} dB")
print(f"Atenuacao minima efetiva com sosfiltfilt: {stop_atten_eff:.1f} dB")

filtered = signal.sosfiltfilt(sos, audio, axis=0)

freqs, S_noise, S_filtered = compute_spectra(audio, filtered, fs)

fig, axes = plt.subplots(3, 1, figsize=(12, 12))
fig.suptitle("Filtro IIR Butterworth Rejeita-Faixa - Resultados", fontsize=14, fontweight="bold")

ax = axes[0]
ax.plot(w, H_db_eff, color="royalblue", lw=1.5, label="Resposta efetiva (sosfiltfilt)")
ax.axvspan(stop_low, stop_high, color="red", alpha=0.08, label="Faixa de rejeicao")
ax.axvline(stop_low, color="red", ls="--", lw=1)
ax.axvline(stop_high, color="red", ls="--", lw=1)
ax.axhline(-ATTEN_DB, color="orange", ls=":", lw=1, label=f"-{ATTEN_DB:.0f} dB")
ax.set_xlim(0, nyq)
ax.set_ylim(-120, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("a) Resposta em Frequencia do Filtro")
ax.legend()
ax.grid(True, alpha=0.4)

ax = axes[1]
ax.plot(freqs, S_noise, color="steelblue", lw=0.8)
ax.axvline(NOISE_FREQ, color="red", ls="--", lw=1, label=f"Tom: {NOISE_FREQ:.0f} Hz")
ax.set_xlim(0, nyq)
ax.set_ylim(-120, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude relativa (dB)")
ax.set_title("b) Espectro de Frequencia - Sinal com Ruido")
ax.legend()
ax.grid(True, alpha=0.4)

ax = axes[2]
ax.plot(freqs, S_filtered, color="seagreen", lw=0.8)
ax.axvline(NOISE_FREQ, color="red", ls="--", lw=1, label=f"Tom removido: {NOISE_FREQ:.0f} Hz")
ax.set_xlim(0, nyq)
ax.set_ylim(-120, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude relativa (dB)")
ax.set_title("c) Espectro de Frequencia - Sinal Filtrado")
ax.legend()
ax.grid(True, alpha=0.4)

plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(OUTPUT_PNG, dpi=150)

out = np.clip(filtered, -32768, 32767).astype(np.int16)
wav.write(OUTPUT_WAV, fs, out)
print("Grafico salvo:", OUTPUT_PNG)
print("Audio salvo  :", OUTPUT_WAV)
if plt.get_backend().lower() != "agg":
    plt.show()
