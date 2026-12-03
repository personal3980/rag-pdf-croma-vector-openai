import chromadb
from openai import OpenAI

from backend.config import DB_DIR, EMBEDDING_MODEL, api_key


def database():
    return chromadb.PersistentClient(path=str(DB_DIR))


def embed(texts):
    client = OpenAI(api_key=api_key("OPENAI_EMBEDDING_API_KEY"))
    result = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in sorted(result.data, key=lambda item: item.index)]
