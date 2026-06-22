from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


BASE_DIR = Path(__file__).resolve().parent
INPUT = BASE_DIR / "imagem_listras.png"
OUTPUT_IMAGE = BASE_DIR / "imagem_listras_filtrada.png"
OUTPUT_PLOT = BASE_DIR / "filtro_listras_resultados.png"

NOTCH_WIDTH = 2.0
LOW_FREQUENCY_RADIUS = 30.0


def load_image(path):
    image = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)
    # A luminancia e usada apenas para localizar o ruido no espectro.
    luminance = 0.299 * image[..., 0] + 0.587 * image[..., 1] + 0.114 * image[..., 2]
    return image, luminance


def centered_fft(channel):
    return np.fft.fftshift(np.fft.fft2(channel))


def build_directional_notch_mask(shape, width, low_frequency_radius):
    rows, cols = shape
    yy, xx = np.indices(shape)
    center_y, center_x = rows // 2, cols // 2

    # Listras horizontais concentram energia no eixo vertical da FFT.
    vertical_axis = np.exp(-((xx - center_x) ** 2) / (2.0 * width**2))

    # O centro guarda o valor medio e as formas suaves, portanto e preservado.
    preserve_center = np.exp(
        -((yy - center_y) ** 2) / (2.0 * low_frequency_radius**2)
    )
    return 1.0 - vertical_axis * (1.0 - preserve_center)


if not INPUT.exists():
    raise FileNotFoundError(
        f"Imagem nao encontrada: {INPUT}\n"
        "Coloque imagem_listras.png dentro da pasta Questao 5."
    )

image, luminance = load_image(INPUT)
luminance_fft = centered_fft(luminance)
log_spectrum = np.log1p(np.abs(luminance_fft))
mask = build_directional_notch_mask(
    luminance.shape,
    NOTCH_WIDTH,
    LOW_FREQUENCY_RADIUS,
)

filtered_channels = []
for channel in np.moveaxis(image, -1, 0):
    channel_fft = centered_fft(channel)
    filtered_fft = channel_fft * mask
    filtered_channel = np.real(np.fft.ifft2(np.fft.ifftshift(filtered_fft)))
    filtered_channels.append(filtered_channel)

filtered = np.moveaxis(np.asarray(filtered_channels), 0, -1)
filtered = np.clip(filtered, 0, 255).astype(np.uint8)
Image.fromarray(filtered).save(OUTPUT_IMAGE)

fig, axes = plt.subplots(2, 2, figsize=(12, 10))
fig.suptitle("Remocao de Listras no Dominio da Frequencia", fontsize=14, fontweight="bold")

axes[0, 0].imshow(image.astype(np.uint8))
axes[0, 0].set_title("a) Imagem com Ruido - Dominio Espacial")

axes[0, 1].imshow(log_spectrum, cmap="gray")
axes[0, 1].set_title("b) Espectro da Imagem com Ruido")

axes[1, 0].imshow(mask, cmap="gray", vmin=0, vmax=1)
axes[1, 0].set_title("c) Mascara Notch Direcional")

axes[1, 1].imshow(filtered)
axes[1, 1].set_title("d) Imagem Filtrada - Dominio Espacial")

for ax in axes.flat:
    ax.axis("off")

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig(OUTPUT_PLOT, dpi=150)
print(f"Largura do notch direcional: {NOTCH_WIDTH:.1f} pixels")
print(f"Raio central preservado    : {LOW_FREQUENCY_RADIUS:.1f} pixels")
print("Imagem filtrada salva:", OUTPUT_IMAGE)
print("Grafico salvo         :", OUTPUT_PLOT)

if plt.get_backend().lower() != "agg":
    plt.show()
