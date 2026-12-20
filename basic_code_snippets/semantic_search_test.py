import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
def get_embedding(text):
    res = client.embeddings.create(
        model = os.getenv("EMBED_MODEL"),
        input = text,
    )
    return res.data[0].embedding

def cosine_similarity(A,B):
    dot_prod = numpy.dot(A,B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    
    return dot_prod/(norm_a*norm_b)

txt1 = "py is a programming language"
txt2 = "py is used to write AI related code snippets"
txt3 = "i love eating apples"

embedding1 = get_embedding(txt1)
embedding2 = get_embedding(txt2)
embedding3 = get_embedding(txt3)

similarity12 = cosine_similarity(embedding1,embedding2)
similarity23 = cosine_similarity(embedding2,embedding3)

print("similarity b/w txt1 & txt2 : ", f"{similarity12:.2f}")
print("similarity b/w txt2 & txt3 : ", f"{similarity23:.2f}")