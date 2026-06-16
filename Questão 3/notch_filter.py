from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import scipy.io.wavfile as wav


BASE_DIR = Path(__file__).resolve().parent
INPUT = BASE_DIR / "Sound_Ruido_03.wav"
OUTPUT_WAV = BASE_DIR / "Sound_Filtrado_Notch.wav"
OUTPUT_PNG = BASE_DIR / "filtro_notch_resultados.png"

NOISE_FREQ = 400.0   # Hz
Q = 10.0             # fator de qualidade
ATTEN_DB = 50.0      # dB, referencia visual
ZOOM_LOW = 200.0
ZOOM_HIGH = 700.0


def compute_spectrum(sig, fs, n_fft=65536):
    if sig.ndim > 1:
        sig = sig.mean(axis=1)
    sig = sig.astype(np.float64)
    sig = sig / (np.max(np.abs(sig)) + 1e-12)
    spectrum = np.abs(np.fft.rfft(sig, n=n_fft))
    freqs = np.fft.rfftfreq(n_fft, 1 / fs)
    return freqs, 20 * np.log10(spectrum + 1e-12)


def add_zoom(ax, freqs, spectrum, color):
    axins = ax.inset_axes([0.05, 0.08, 0.28, 0.55])
    mask = (freqs >= ZOOM_LOW) & (freqs <= ZOOM_HIGH)
    axins.plot(freqs[mask], spectrum[mask], color=color, lw=1.0)
    axins.axvline(NOISE_FREQ, color="red", ls="--", lw=1)
    axins.set_xlim(ZOOM_LOW, ZOOM_HIGH)
    axins.set_ylim(-100, 5)
    axins.set_title("Zoom: 200-700 Hz", fontsize=8)
    axins.grid(True, alpha=0.3)


fs, data = wav.read(INPUT)
audio = data.astype(np.float64)
nyq = fs / 2

b, a = signal.iirnotch(NOISE_FREQ, Q, fs)

w, H = signal.freqz(b, a, worN=8192, fs=fs)
H_db_eff = 2 * 20 * np.log10(np.maximum(np.abs(H), 1e-12))

bw_3db = NOISE_FREQ / Q
idx_noise = np.argmin(np.abs(w - NOISE_FREQ))
print(f"Frequencia central    : {NOISE_FREQ:.0f} Hz")
print(f"Fator Q               : {Q:.1f}")
print(f"Largura de banda -3 dB: {bw_3db:.1f} Hz")
print(f"Atenuacao efetiva     : {-H_db_eff[idx_noise]:.1f} dB")

filtered = signal.filtfilt(b, a, audio, axis=0)

f_noise, S_noise = compute_spectrum(audio, fs)
f_filtered, S_filtered = compute_spectrum(filtered, fs)

fig, axes = plt.subplots(3, 1, figsize=(12, 12))
fig.suptitle("Filtro Notch IIR - Resultados", fontsize=14, fontweight="bold")

ax = axes[0]
ax.plot(w, H_db_eff, color="royalblue", lw=1.5, label="Resposta efetiva (filtfilt)")
ax.axvline(NOISE_FREQ, color="red", ls="--", lw=1, label=f"Notch: {NOISE_FREQ:.0f} Hz")
ax.axhline(-ATTEN_DB, color="orange", ls=":", lw=1, label=f"-{ATTEN_DB:.0f} dB")
ax.set_xlim(0, nyq)
ax.set_ylim(-100, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title(f"a) Resposta em Frequencia do Filtro Notch | Q = {Q:.1f}, f0 = {NOISE_FREQ:.0f} Hz")
ax.legend()
ax.grid(True, alpha=0.4)

axins = ax.inset_axes([0.05, 0.08, 0.28, 0.55])
mask = (w >= ZOOM_LOW) & (w <= ZOOM_HIGH)
axins.plot(w[mask], H_db_eff[mask], color="royalblue", lw=1.5)
axins.axvline(NOISE_FREQ, color="red", ls="--", lw=1)
axins.axhline(-ATTEN_DB, color="orange", ls=":", lw=1)
axins.set_xlim(ZOOM_LOW, ZOOM_HIGH)
axins.set_ylim(-100, 5)
axins.set_title("Zoom: 200-700 Hz", fontsize=8)
axins.grid(True, alpha=0.3)

ax = axes[1]
ax.plot(f_noise, S_noise, color="steelblue", lw=0.8)
ax.axvline(NOISE_FREQ, color="red", ls="--", lw=1, label=f"Tom: {NOISE_FREQ:.0f} Hz")
ax.set_xlim(0, nyq)
ax.set_ylim(-100, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("b) Espectro de Frequencia - Sinal com Ruido")
ax.legend()
ax.grid(True, alpha=0.4)
add_zoom(ax, f_noise, S_noise, "steelblue")

ax = axes[2]
ax.plot(f_filtered, S_filtered, color="seagreen", lw=0.8)
ax.axvline(NOISE_FREQ, color="red", ls="--", lw=1, label=f"Tom removido: {NOISE_FREQ:.0f} Hz")
ax.set_xlim(0, nyq)
ax.set_ylim(-100, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("c) Espectro de Frequencia - Sinal Filtrado")
ax.legend()
ax.grid(True, alpha=0.4)
add_zoom(ax, f_filtered, S_filtered, "seagreen")

plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(OUTPUT_PNG, dpi=150)

out = np.clip(filtered, -32768, 32767).astype(np.int16)
wav.write(OUTPUT_WAV, fs, out)
print("Grafico salvo:", OUTPUT_PNG)
print("Audio salvo  :", OUTPUT_WAV)
if plt.get_backend().lower() != "agg":
    plt.show()
