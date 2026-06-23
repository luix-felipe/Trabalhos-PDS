from pathlib import Path
import sys


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
sys.path.insert(0, str(ROOT_DIR))

from analise_fft import executar_cli


if __name__ == "__main__":
    executar_cli(
        arquivo_padrao=BASE_DIR / "Sound_Ruido_03.wav",
        salvar_padrao=BASE_DIR / "fft_ruido_03.png",
        titulo="Questao 3 - FFT do audio com ruido",
    )
