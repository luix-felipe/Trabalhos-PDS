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


INPUT = BASE_DIR / "Sound_Ruido_03.wav"
OUTPUT_WAV = BASE_DIR / "Sound_Filtrado_Notch.wav"
OUTPUT_PNG = BASE_DIR / "filtro_notch_resultados.png"

NOISE_FREQ = estimar_frequencia_ruido(INPUT)
Q = 10.0             # fator de qualidade
ZOOM_LOW = 200.0
ZOOM_HIGH = 700.0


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

    # A referencia comum deixa a reducao do tom visivel no zoom.
    reference = np.max(original_power) + 1e-30
    original_db = 10 * np.log10(original_power / reference + 1e-30)
    filtered_db = 10 * np.log10(filtered_power / reference + 1e-30)
    return freqs, original_db, filtered_db


def add_zoom(ax, freqs, spectrum, color):
    axins = ax.inset_axes([0.05, 0.08, 0.28, 0.55])
    mask = (freqs >= ZOOM_LOW) & (freqs <= ZOOM_HIGH)
    axins.plot(freqs[mask], spectrum[mask], color=color, lw=1.0)
    axins.axvline(NOISE_FREQ, color="red", ls="--", lw=1)
    axins.set_xlim(ZOOM_LOW, ZOOM_HIGH)
    axins.set_ylim(-120, 5)
    axins.set_title("Zoom: 200-700 Hz", fontsize=8)
    axins.grid(True, alpha=0.3)


fs, data = wav.read(INPUT)
audio = data.astype(np.float64)
nyq = fs / 2

b, a = signal.iirnotch(NOISE_FREQ, Q, fs)

# Inclui exatamente 400 Hz na grade para representar o centro do notch.
frequency_grid = np.unique(np.append(np.linspace(0, nyq, 65536), NOISE_FREQ))
w, H = signal.freqz(b, a, worN=frequency_grid, fs=fs)
H_db_eff = 2 * 20 * np.log10(np.maximum(np.abs(H), 1e-12))

bw_3db = NOISE_FREQ / Q
print(f"Frequencia central    : {NOISE_FREQ:.0f} Hz")
print(f"Frequencia estimada pela FFT: {NOISE_FREQ:.2f} Hz")
print(f"Fator Q               : {Q:.1f}")
print(f"Largura de banda -3 dB: {bw_3db:.1f} Hz")
print("Atenuacao teorica no centro: idealmente infinita")

# filtfilt remove o atraso de fase e aplica o notch duas vezes.
filtered = signal.filtfilt(b, a, audio, axis=0)

freqs, S_noise, S_filtered = compute_spectra(audio, filtered, fs)

fig, axes = plt.subplots(3, 1, figsize=(12, 12))
fig.suptitle("Filtro Notch IIR - Resultados", fontsize=14, fontweight="bold")

ax = axes[0]
ax.plot(w, H_db_eff, color="royalblue", lw=1.5, label="Resposta efetiva (filtfilt)")
ax.axvline(NOISE_FREQ, color="red", ls="--", lw=1, label=f"Notch: {NOISE_FREQ:.0f} Hz")
ax.set_xlim(0, nyq)
ax.set_ylim(-120, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title(f"a) Resposta em Frequencia do Filtro Notch | Q = {Q:.1f}, f0 = {NOISE_FREQ:.0f} Hz")
ax.legend()
ax.grid(True, alpha=0.4)

axins = ax.inset_axes([0.05, 0.08, 0.28, 0.55])
mask = (w >= ZOOM_LOW) & (w <= ZOOM_HIGH)
axins.plot(w[mask], H_db_eff[mask], color="royalblue", lw=1.5)
axins.axvline(NOISE_FREQ, color="red", ls="--", lw=1)
axins.set_xlim(ZOOM_LOW, ZOOM_HIGH)
axins.set_ylim(-120, 5)
axins.set_title("Zoom: 200-700 Hz", fontsize=8)
axins.grid(True, alpha=0.3)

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
add_zoom(ax, freqs, S_noise, "steelblue")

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
add_zoom(ax, freqs, S_filtered, "seagreen")

plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(OUTPUT_PNG, dpi=150)

out = np.clip(filtered, -32768, 32767).astype(np.int16)
wav.write(OUTPUT_WAV, fs, out)
print("Grafico salvo:", OUTPUT_PNG)
print("Audio salvo  :", OUTPUT_WAV)
if plt.get_backend().lower() != "agg":
    plt.show()
