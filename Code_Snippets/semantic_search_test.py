import os

import numpy
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def get_embedding(text: str):
    response = client.embeddings.create(model=os.getenv("EMBEDDING_MODEL"), input=text)
    return response.data[0].embedding


def cosine_similarity(A: list[float], B: list[float]):
    dot_product = numpy.dot(A, B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_product / (norm_a * norm_b)


text1 = "Python is a programming language."
text2 = "Python is relevant for AI related coding."
text3 = "Use dipper at night."

embedding1 = get_embedding(text1)
embedding2 = get_embedding(text2)
embedding3 = get_embedding(text3)

similarity_12 = cosine_similarity(embedding1, embedding2)
similarity_23 = cosine_similarity(embedding2, embedding3)
similarity_13 = cosine_similarity(embedding1, embedding3)

print("Similarity between text 1 and text 2: ", similarity_12)
print("Similarity between text 2 and text 3: ", similarity_23)
print("Similarity between text 1 and text 3: ", similarity_13)
