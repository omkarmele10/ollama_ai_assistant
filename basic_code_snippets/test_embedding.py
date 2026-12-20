import os

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

res = client.embeddings.create(
    model = os.getenv("EMBED_MODEL"),
    input = ["Software developers are the person who never stops learning","steel is a good aloy"]
)
print(res.data[0].embedding[:5])
print(res.data[1].embedding[:5])