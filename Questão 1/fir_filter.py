from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import scipy.io.wavfile as wav


BASE_DIR = Path(__file__).resolve().parent
INPUT = BASE_DIR / "Sound_Ruido_01.wav"
OUTPUT_WAV = BASE_DIR / "Sound_Filtrado.wav"
OUTPUT_PNG = BASE_DIR / "filtro_fir_resultados.png"

NOISE_FREQ = 7000.0       # Hz
STOP_BW = 2000.0          # Hz, largura da faixa de rejeicao pedida
ATTEN_DB = 50.0           # dB, atenuacao minima na rejeicao
DESIGN_ATTEN_DB = 56.0    # dB, margem para garantir a especificacao
TRANSITION_WIDTH = 500.0  # Hz, margem entre passagem e rejeicao


def compute_spectrum(sig, fs, n_fft=65536):
    if sig.ndim > 1:
        sig = sig.mean(axis=1)
    sig = sig.astype(np.float64)
    sig = sig / (np.max(np.abs(sig)) + 1e-12)
    spectrum = np.abs(np.fft.rfft(sig, n=n_fft))
    freqs = np.fft.rfftfreq(n_fft, 1 / fs)
    return freqs, 20 * np.log10(spectrum + 1e-12)


fs, data = wav.read(INPUT)
audio = data.astype(np.float64)
nyq = fs / 2

stop_low = NOISE_FREQ - STOP_BW / 2
stop_high = NOISE_FREQ + STOP_BW / 2

pass_low = max(0.0, stop_low - TRANSITION_WIDTH)
pass_high = min(nyq, stop_high + TRANSITION_WIDTH)
cutoff_low = (pass_low + stop_low) / 2
cutoff_high = (stop_high + pass_high) / 2

numtaps, beta = signal.kaiserord(DESIGN_ATTEN_DB, TRANSITION_WIDTH / nyq)
numtaps = numtaps | 1

h = signal.firwin(
    numtaps,
    [cutoff_low, cutoff_high],
    pass_zero=True,
    window=("kaiser", beta),
    fs=fs,
)

print(f"Ordem do filtro : {numtaps - 1}")
print(f"Faixa de rejeicao: {stop_low:.0f} - {stop_high:.0f} Hz")
print(f"Largura de transicao: {TRANSITION_WIDTH:.0f} Hz")

w, H = signal.freqz(h, worN=8192, fs=fs)
H_db = 20 * np.log10(np.maximum(np.abs(H), 1e-12))
stop_mask = (w >= stop_low) & (w <= stop_high)
stop_atten = -np.max(H_db[stop_mask])
print(f"Atenuacao minima estimada na rejeicao: {stop_atten:.1f} dB")

filtered = signal.lfilter(h, [1.0], audio, axis=0)

f_noise, S_noise = compute_spectrum(audio, fs)
f_filtered, S_filtered = compute_spectrum(filtered, fs)

fig, axes = plt.subplots(3, 1, figsize=(12, 12))
fig.suptitle("Filtro FIR Rejeita-Faixa - Resultados", fontsize=14, fontweight="bold")

ax = axes[0]
ax.plot(w, H_db, color="royalblue", lw=1.5)
ax.axvspan(stop_low, stop_high, color="red", alpha=0.08, label="Faixa de rejeicao")
ax.axvline(stop_low, color="red", ls="--", lw=1)
ax.axvline(stop_high, color="red", ls="--", lw=1)
ax.axhline(-ATTEN_DB, color="orange", ls=":", lw=1, label=f"-{ATTEN_DB:.0f} dB")
ax.set_xlim(0, nyq)
ax.set_ylim(-100, 5)
ax.set_xlabel("Frequencia (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("a) Resposta em Frequencia do Filtro")
ax.legend()
ax.grid(True, alpha=0.4)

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

plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(OUTPUT_PNG, dpi=150)

out = np.clip(filtered, -32768, 32767).astype(np.int16)
wav.write(OUTPUT_WAV, fs, out)
print("Grafico salvo:", OUTPUT_PNG)
print("Audio salvo  :", OUTPUT_WAV)
if plt.get_backend().lower() != "agg":
    plt.show()
