
from sapri.document_intelligence.pdf_reader import prepare_pdf
from sapri.providers.openrouter_multimodal import (
    OpenRouterMultimodalProvider,
)

PDF_PATH = r"C:\Users\aksam\Downloads\aksa_cv.pdf"

print("Preparing PDF...")

pdf_data = prepare_pdf(PDF_PATH)

print("PDF prepared successfully!")
print("Filename:", pdf_data["filename"])

provider = OpenRouterMultimodalProvider()

print("\nSending PDF to SAPRI AI...")

answer = provider.analyze_pdf(
    pdf_data,
    prompt=(
        "Analisis dokumen PDF ini. "
        "Jelaskan topik utama, tujuan dokumen, "
        "poin-poin penting, dan kesimpulannya. "
        "Gunakan bahasa Indonesia yang mudah dipahami."
    ),
)

print("\n" + "=" * 50)
print("SAPRI PDF ANALYSIS")
print("=" * 50)
print(answer)
