
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

models = client.models.list()

print("\nALL AVAILABLE MODELS:\n")

for model in sorted(models.data, key=lambda item: item.id):
    print(model.id)
