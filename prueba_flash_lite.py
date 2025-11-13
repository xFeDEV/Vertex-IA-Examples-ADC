import os
import time
from dotenv import load_dotenv
from google import genai

# Cargar variables de entorno desde .env
load_dotenv()

# Obtener proyecto de las variables de entorno
project_id = os.getenv('GOOGLE_CLOUD_PROJECT')

# Para este modelo específico, usar location="global" como indica la documentación
# El cliente usa automáticamente GOOGLE_APPLICATION_CREDENTIALS del .env
client = genai.Client(vertexai=True, project=project_id, location="global")

print("🚀 Probando Gemini 2.5 Flash-Lite Preview")
print("=" * 60)

# Medir tiempo de respuesta
start_time = time.time()

response = client.models.generate_content(
    model="gemini-2.5-flash-lite-preview-09-2025",
    contents="Explain quantum computing in simple terms",
)

end_time = time.time()
elapsed_time = end_time - start_time

print(response.text)
print("\n" + "=" * 60)
print(f"⏱️  Tiempo de respuesta: {elapsed_time:.2f} segundos ({elapsed_time * 1000:.0f} ms)")
print("=" * 60)
