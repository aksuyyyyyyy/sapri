
from sapri.core.assistant import AIAssistant
from sapri.document_intelligence.image_reader import prepare_image

IMAGE_PATH = r"C:\Users\aksam\Downloads\screenshot.png"

print("Preparing attachment...")

attachment = prepare_image(IMAGE_PATH)

assistant = AIAssistant()

print("Sending attachment through AIAssistant...")

response, conversation_id = assistant.chat(
    prompt="Jelaskan isi gambar ini secara detail.",
    attachment=attachment,
)

print("\nSAPRI RESPONSE:")
print(response)

print("\nConversation ID:", conversation_id)
