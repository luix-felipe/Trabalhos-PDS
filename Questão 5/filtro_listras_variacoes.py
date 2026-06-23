from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


BASE_DIR = Path(__file__).resolve().parent
INPUT = BASE_DIR / "imagem_listras.png"
OUTPUT_DIR = BASE_DIR / "resultados_variacoes"
OUTPUT_COMPARISON = OUTPUT_DIR / "comparacao_variacoes.png"
OUTPUT_CSV = OUTPUT_DIR / "resumo_variacoes.csv"

NOTCH_WIDTHS = (1.0, 2.0, 4.0, 8.0)
LOW_FREQUENCY_RADII = (10.0, 30.0, 60.0)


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


def filter_image(image, mask):
    filtered_channels = []

    for channel in np.moveaxis(image, -1, 0):
        channel_fft = centered_fft(channel)
        filtered_fft = channel_fft * mask
        filtered_channel = np.real(np.fft.ifft2(np.fft.ifftshift(filtered_fft)))
        filtered_channels.append(filtered_channel)

    filtered = np.moveaxis(np.asarray(filtered_channels), 0, -1)
    return np.clip(filtered, 0, 255).astype(np.uint8)


def stripe_residual_indicator(luminance):
    spectrum = np.abs(centered_fft(luminance))
    rows, cols = luminance.shape
    center_y, center_x = rows // 2, cols // 2

    yy, xx = np.indices(luminance.shape)
    distance_from_center = np.hypot(yy - center_y, xx - center_x)

    # Mede energia no eixo vertical, ignorando o centro da FFT.
    vertical_band = np.abs(xx - center_x) <= 2
    outside_center = distance_from_center > 30
    return float(np.mean(np.log1p(spectrum[vertical_band & outside_center])))


def luminance_from_rgb(image):
    image = image.astype(np.float64)
    return 0.299 * image[..., 0] + 0.587 * image[..., 1] + 0.114 * image[..., 2]


if not INPUT.exists():
    raise FileNotFoundError(
        f"Imagem nao encontrada: {INPUT}\n"
        "Coloque imagem_listras.png dentro da pasta Questao 5."
    )

OUTPUT_DIR.mkdir(exist_ok=True)

image, luminance = load_image(INPUT)
results = [
    {
        "status": "original",
        "largura_notch": "",
        "raio_central": "",
        "indicador_listras_residuais": stripe_residual_indicator(luminance),
        "arquivo": INPUT.name,
        "erro": "",
        "image": image.astype(np.uint8),
    }
]

for low_frequency_radius in LOW_FREQUENCY_RADII:
    for notch_width in NOTCH_WIDTHS:
        output_name = (
            f"imagem_filtrada_notch_{notch_width:g}_raio_{low_frequency_radius:g}.png"
        )
        output_path = OUTPUT_DIR / output_name

        try:
            mask = build_directional_notch_mask(
                luminance.shape,
                notch_width,
                low_frequency_radius,
            )
            filtered = filter_image(image, mask)
            Image.fromarray(filtered).save(output_path)
            indicator = stripe_residual_indicator(luminance_from_rgb(filtered))

            results.append(
                {
                    "status": "ok",
                    "largura_notch": notch_width,
                    "raio_central": low_frequency_radius,
                    "indicador_listras_residuais": indicator,
                    "arquivo": output_name,
                    "erro": "",
                    "image": filtered,
                }
            )
        except Exception as error:
            # Mesmo se uma combinacao falhar, o resumo registra o problema
            # e as demais variacoes continuam sendo geradas.
            results.append(
                {
                    "status": "erro",
                    "largura_notch": notch_width,
                    "raio_central": low_frequency_radius,
                    "indicador_listras_residuais": "",
                    "arquivo": output_name,
                    "erro": str(error),
                    "image": None,
                }
            )

with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as csv_file:
    fieldnames = [
        "status",
        "largura_notch",
        "raio_central",
        "indicador_listras_residuais",
        "arquivo",
        "erro",
    ]
    writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
    writer.writeheader()

    for result in results:
        row = {field: result[field] for field in fieldnames}
        if isinstance(row["indicador_listras_residuais"], float):
            row["indicador_listras_residuais"] = (
                f"{row['indicador_listras_residuais']:.6f}"
            )
        writer.writerow(row)

plot_results = [result for result in results if result["image"] is not None]
cols = 4
rows = int(np.ceil(len(plot_results) / cols))
fig, axes = plt.subplots(rows, cols, figsize=(16, 4 * rows))
axes = np.atleast_1d(axes).ravel()

for ax, result in zip(axes, plot_results):
    ax.imshow(result["image"])
    ax.axis("off")

    if result["status"] == "original":
        title = "Original"
    else:
        title = (
            f"notch={result['largura_notch']:g}, "
            f"raio={result['raio_central']:g}\n"
            f"indicador={result['indicador_listras_residuais']:.3f}"
        )
    ax.set_title(title)

for ax in axes[len(plot_results) :]:
    ax.axis("off")

fig.suptitle("Comparacao de Filtros Notch Direcionais", fontsize=14, fontweight="bold")
plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig(OUTPUT_COMPARISON, dpi=150)

print("Variacoes salvas em:", OUTPUT_DIR)
print("Resumo salvo em     :", OUTPUT_CSV)
print("Comparacao salva em :", OUTPUT_COMPARISON)

if plt.get_backend().lower() != "agg":
    plt.show()
