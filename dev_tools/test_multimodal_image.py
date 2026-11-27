
from sapri.document_intelligence.image_reader import prepare_image
from sapri.providers.openrouter_multimodal import (
    OpenRouterMultimodalProvider,
)

IMAGE_PATH = r"C:\Users\aksam\Downloads\screenshot.png"

print("Preparing image...")

image_data = prepare_image(IMAGE_PATH)

print("Image prepared successfully!")
print("Filename:", image_data["filename"])

provider = OpenRouterMultimodalProvider()

print("\nSending image to SAPRI Vision AI...")

answer = provider.analyze_image(
    image_data,
    prompt=(
        "Jelaskan isi gambar ini secara detail. "
        "Identifikasi teks, objek, dan informasi penting "
        "yang terlihat. Gunakan bahasa Indonesia."
    ),
)

print("\n" + "=" * 50)
print("SAPRI VISION AI RESPONSE")
print("=" * 50)
print(answer)
