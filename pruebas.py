import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai.types import HttpOptions

# Cargar variables de entorno desde .env
load_dotenv()

client = genai.Client(http_options=HttpOptions(api_version="v1"))

print("🚀 Probando Gemini 2.5 Pro")
print("=" * 60)

# Medir tiempo de respuesta
start_time = time.time()

response = client.models.generate_content(
    model="gemini-2.5-pro",
    contents="How does AI work?",
)

end_time = time.time()
elapsed_time = end_time - start_time

print(response.text)
print("\n" + "=" * 60)
print(f"⏱️  Tiempo de respuesta: {elapsed_time:.2f} segundos ({elapsed_time * 1000:.0f} ms)")
print("=" * 60)