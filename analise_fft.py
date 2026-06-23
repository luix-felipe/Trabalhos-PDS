from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
from scipy import signal
from scipy.io import wavfile


DEFAULT_N_FFT = 65_536
DEFAULT_TOP = 8
DEFAULT_MIN_FREQ = 20.0
DEFAULT_PEAK_DISTANCE_HZ = 20.0
DEFAULT_PROMINENCE_RATIO = 0.005


def carregar_audio(caminho: str | Path) -> tuple[int, np.ndarray]:
    """Load a WAV file as a mono float64 signal normalized to roughly [-1, 1]."""
    fs, data = wavfile.read(Path(caminho))

    if data.ndim == 2:
        data = data.mean(axis=1)

    audio = data.astype(np.float64)
    if np.issubdtype(data.dtype, np.integer):
        max_value = np.iinfo(data.dtype).max
        audio = audio / max_value

    return fs, audio


def calcular_espectro(
    audio: np.ndarray,
    fs: int,
    n_fft: int = DEFAULT_N_FFT,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return frequency, spectrum power and relative level in dB using Welch/FFT."""
    if len(audio) == 0:
        raise ValueError("O arquivo de audio nao contem amostras.")

    mono = audio.astype(np.float64)
    mono = mono - np.mean(mono)
    nperseg = min(int(n_fft), len(mono))

    freqs, power = signal.welch(
        mono,
        fs=fs,
        window="hann",
        nperseg=nperseg,
        noverlap=nperseg // 2,
        detrend="constant",
        scaling="spectrum",
    )
    reference = np.max(power) + 1e-30
    level_db = 10 * np.log10(power / reference + 1e-30)
    return freqs, power, level_db


def calcular_fft(
    audio: np.ndarray,
    fs: int,
    n_fft: int = DEFAULT_N_FFT,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compatibility helper: return positive FFT frequencies, magnitude and phase."""
    n_fft = min(int(n_fft), len(audio))
    window = signal.windows.hann(n_fft, sym=False)
    trecho = audio[:n_fft].astype(np.float64)
    trecho = trecho - np.mean(trecho)

    espectro = np.fft.rfft(trecho * window, n=n_fft)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / fs)
    magnitude = np.abs(espectro)
    fase = np.angle(espectro)
    return freqs, magnitude, fase


def detectar_picos(
    freqs: np.ndarray,
    power: np.ndarray,
    top_n: int = DEFAULT_TOP,
    min_freq: float = DEFAULT_MIN_FREQ,
    fmax: float | None = None,
    prominence_ratio: float = DEFAULT_PROMINENCE_RATIO,
    distance_hz: float = DEFAULT_PEAK_DISTANCE_HZ,
) -> list[dict[str, float]]:
    """Find the strongest spectral peaks, ignoring DC and very low frequencies."""
    if len(freqs) != len(power):
        raise ValueError("freqs e power precisam ter o mesmo tamanho.")

    mask = freqs >= min_freq
    if fmax is not None:
        mask &= freqs <= fmax

    freqs_roi = freqs[mask]
    power_roi = power[mask]
    if len(freqs_roi) == 0:
        return []

    freq_step = freqs_roi[1] - freqs_roi[0] if len(freqs_roi) > 1 else 1.0
    distance_bins = max(1, int(round(distance_hz / freq_step)))
    prominence = np.max(power_roi) * prominence_ratio

    peak_indices, props = signal.find_peaks(
        power_roi,
        distance=distance_bins,
        prominence=prominence,
    )

    if len(peak_indices) == 0:
        peak_indices = np.array([int(np.argmax(power_roi))])
        prominences = np.array([0.0])
    else:
        prominences = props.get("prominences", np.zeros_like(peak_indices, dtype=float))

    order = np.argsort(power_roi[peak_indices])[-top_n:][::-1]
    reference = np.max(power) + 1e-30

    picos: list[dict[str, float]] = []
    for pos in order:
        idx = peak_indices[pos]
        valor = power_roi[idx]
        picos.append(
            {
                "freq_hz": float(freqs_roi[idx]),
                "power": float(valor),
                "level_db": float(10 * np.log10(valor / reference + 1e-30)),
                "prominence": float(prominences[pos]),
            }
        )

    return picos


def estimar_frequencia_ruido(
    caminho: str | Path,
    n_fft: int = DEFAULT_N_FFT,
    min_freq: float = DEFAULT_MIN_FREQ,
    fmax: float | None = None,
) -> float:
    """Return the strongest tonal peak frequency found in the noisy audio."""
    fs, audio = carregar_audio(caminho)
    freqs, power, _ = calcular_espectro(audio, fs, n_fft)
    picos = detectar_picos(freqs, power, top_n=1, min_freq=min_freq, fmax=fmax)

    if not picos:
        raise RuntimeError(f"Nenhum pico de ruido foi detectado em {caminho}.")

    return picos[0]["freq_hz"]


def imprimir_relatorio(
    caminho: str | Path,
    fs: int,
    audio: np.ndarray,
    n_fft: int,
    picos: Iterable[dict[str, float]],
) -> None:
    caminho = Path(caminho)
    duracao = len(audio) / fs
    resolucao = fs / min(n_fft, len(audio))

    print()
    print("=" * 62)
    print("ANALISE FFT DO AUDIO COM RUIDO")
    print("=" * 62)
    print(f"Arquivo              : {caminho}")
    print(f"Taxa de amostragem   : {fs} Hz")
    print(f"Duracao              : {duracao:.2f} s")
    print(f"Amostras             : {len(audio):,}")
    print(f"Janela FFT/Welch     : {min(n_fft, len(audio)):,} pontos")
    print(f"Resolucao espectral  : {resolucao:.4f} Hz/bin")
    print("-" * 62)
    print(f"{'#':>3}  {'Frequencia (Hz)':>16}  {'Nivel relativo (dB)':>20}")
    print("-" * 62)

    picos = list(picos)
    for i, pico in enumerate(picos, start=1):
        marcador = " <- frequencia de ruido estimada" if i == 1 else ""
        print(f"{i:>3}  {pico['freq_hz']:>16.2f}  {pico['level_db']:>20.1f}{marcador}")

    print("=" * 62)
    print()


def plotar_analise(
    caminho: str | Path,
    fs: int,
    audio: np.ndarray,
    freqs: np.ndarray,
    level_db: np.ndarray,
    picos: list[dict[str, float]],
    fmax: float | None = None,
    titulo: str | None = None,
    salvar: str | Path | None = None,
    mostrar: bool = True,
) -> None:
    nyquist = fs / 2
    limite = fmax if fmax is not None else nyquist
    tempo = np.arange(len(audio)) / fs
    n_plot = min(len(audio), int(0.05 * fs))
    mask = freqs <= limite

    fig, axes = plt.subplots(2, 1, figsize=(12, 8))
    fig.suptitle(titulo or f"Analise FFT - {Path(caminho).name}", fontweight="bold")

    axes[0].plot(tempo[:n_plot] * 1000, audio[:n_plot], color="steelblue", lw=0.8)
    axes[0].set_title("Sinal no dominio do tempo (primeiros 50 ms)")
    axes[0].set_xlabel("Tempo (ms)")
    axes[0].set_ylabel("Amplitude")
    axes[0].grid(True, alpha=0.35)

    axes[1].plot(freqs[mask], level_db[mask], color="steelblue", lw=0.8)
    for i, pico in enumerate(picos[:5], start=1):
        axes[1].axvline(
            pico["freq_hz"],
            color="crimson" if i == 1 else "darkorange",
            ls="--",
            lw=1.0,
            label=f"Pico {i}: {pico['freq_hz']:.1f} Hz",
        )

    axes[1].set_title("Espectro de frequencia do audio com ruido")
    axes[1].set_xlabel("Frequencia (Hz)")
    axes[1].set_ylabel("Nivel relativo (dB)")
    axes[1].set_xlim(0, limite)
    axes[1].set_ylim(-100, 5)
    axes[1].legend(fontsize=8)
    axes[1].grid(True, alpha=0.35)

    plt.tight_layout(rect=[0, 0, 1, 0.95])

    if salvar is not None:
        destino = Path(salvar)
        destino.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(destino, dpi=150)
        print(f"Grafico FFT salvo: {destino}")

    if mostrar:
        plt.show()
    else:
        plt.close(fig)


def analisar_arquivo(
    caminho: str | Path,
    n_fft: int = DEFAULT_N_FFT,
    top: int = DEFAULT_TOP,
    min_freq: float = DEFAULT_MIN_FREQ,
    fmax: float | None = None,
    salvar: str | Path | None = None,
    mostrar: bool = True,
    titulo: str | None = None,
) -> list[dict[str, float]]:
    fs, audio = carregar_audio(caminho)
    freqs, power, level_db = calcular_espectro(audio, fs, n_fft)
    picos = detectar_picos(freqs, power, top_n=top, min_freq=min_freq, fmax=fmax)

    imprimir_relatorio(caminho, fs, audio, n_fft, picos)
    if salvar is not None or mostrar:
        plotar_analise(caminho, fs, audio, freqs, level_db, picos, fmax, titulo, salvar, mostrar)

    return picos


def _arquivo_padrao_do_diretorio() -> Path | None:
    candidatos = sorted(Path.cwd().glob("Sound_Ruido_*.wav"))
    return candidatos[0] if len(candidatos) == 1 else None


def _build_parser(arquivo_padrao: str | Path | None, salvar_padrao: str | Path | None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analise FFT para identificar frequencia de ruido em WAV.")
    parser.add_argument("arquivo", nargs="?", default=arquivo_padrao, help="Caminho do arquivo WAV com ruido.")
    parser.add_argument("--n-fft", "--n_fft", dest="n_fft", type=int, default=DEFAULT_N_FFT)
    parser.add_argument("--top", type=int, default=DEFAULT_TOP, help="Quantidade de picos exibidos.")
    parser.add_argument("--min-freq", type=float, default=DEFAULT_MIN_FREQ, help="Frequencia minima analisada.")
    parser.add_argument("--fmax", type=float, default=None, help="Frequencia maxima analisada/plotada.")
    parser.add_argument("--salvar", type=str, default=salvar_padrao, help="Caminho do PNG de saida.")
    parser.add_argument("--sem-plot", action="store_true", help="Nao abre janela; apenas imprime/salva.")
    return parser


def executar_cli(
    argv: list[str] | None = None,
    arquivo_padrao: str | Path | None = None,
    salvar_padrao: str | Path | None = None,
    titulo: str | None = None,
) -> list[dict[str, float]]:
    if arquivo_padrao is None:
        arquivo_padrao = _arquivo_padrao_do_diretorio()

    parser = _build_parser(arquivo_padrao, salvar_padrao)
    args = parser.parse_args(argv)

    if args.arquivo is None:
        parser.error("informe um arquivo WAV ou execute dentro de uma pasta com um unico Sound_Ruido_*.wav")

    return analisar_arquivo(
        caminho=args.arquivo,
        n_fft=args.n_fft,
        top=args.top,
        min_freq=args.min_freq,
        fmax=args.fmax,
        salvar=args.salvar,
        mostrar=not args.sem_plot,
        titulo=titulo,
    )


def main() -> None:
    executar_cli()


if __name__ == "__main__":
    main()
