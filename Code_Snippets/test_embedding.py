import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

response = client.embeddings.create(
    model=os.getenv("EMBEDDING_MODEL"), input="I am a good boy"
)

for i, emb in enumerate(response.data):
    print(f"Embedding {i}: Length {len(emb.embedding)}")
    print(emb.embedding[:5])
