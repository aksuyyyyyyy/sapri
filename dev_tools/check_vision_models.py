
import httpx

from sapri.core.config import OPENROUTER_API_KEY

url = "https://openrouter.ai/api/v1/models"

headers = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}"
}

params = {
    "input_modalities": "image"
}

response = httpx.get(
    url,
    params=params,
    headers=headers,
    timeout=30
)

response.raise_for_status()

models = response.json()["data"]

free_models = [
    model for model in models
    if model["id"].endswith(":free")
]

if not free_models:
    print("Tidak ada model vision gratis ditemukan.")
else:
    print("DAFTAR MODEL VISION GRATIS:\n")

    for model in free_models[:25]:
        print(
            f"{model['id']} | "
            f"{model.get('name', 'Unknown')}"
        )
