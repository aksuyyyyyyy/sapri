from sapri.providers.openrouter_multimodal import (
    OpenRouterMultimodalProvider,
)

provider = OpenRouterMultimodalProvider()

print("SAPRI MULTIMODAL PROVIDER READY!")
print("Vision Model:", provider.model)