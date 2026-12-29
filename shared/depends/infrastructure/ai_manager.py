from infrastructure.ai_integrator.embedding_manager import EmbeddingGeminiManager
from infrastructure.ai_integrator.gemini_manager import GeminiManager


def get_ai_manager() -> GeminiManager:
    models = [
        "gemini-3.5-flash-lite",
        "gemini-3.6-flash",
        "gemini-3.1-flash-lite",
    ]
    return GeminiManager(models)

def get_embedding_manager() -> EmbeddingGeminiManager:
    return EmbeddingGeminiManager(
        model="models/gemini-embedding-001",
    )