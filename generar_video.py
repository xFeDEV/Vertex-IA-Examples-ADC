import os
import time
from dotenv import load_dotenv
from google.cloud import aiplatform

# Cargar variables de entorno
load_dotenv()

# Configurar proyecto y región
PROJECT_ID = os.getenv('GOOGLE_CLOUD_PROJECT')
LOCATION = 'us-central1'  # Veo solo está disponible en us-central1
BUCKET_NAME = "video-output-bucket"  # Cambia esto por tu bucket de GCS

# Inicializar Vertex AI
aiplatform.init(project=PROJECT_ID, location=LOCATION)

def generar_video_texto(prompt: str, output_uri: str = None, sample_count: int = 1, resolution: str = "720p", save_local: bool = True):
    """
    Genera un video desde un prompt de texto usando Veo 3.1
    
    Args:
        prompt: Descripción del video a generar
        output_uri: URI de Cloud Storage para guardar el video (ej: gs://bucket/folder/). Si es None, devuelve base64
        sample_count: Número de videos a generar (1-2)
        resolution: Resolución del video ("360p", "720p", o "1080p")
        save_local: Si True, guarda el video localmente (solo funciona si output_uri es None)
    """
    
    print(f"🎬 Generando video con el prompt: '{prompt}'")
    print(f"📊 Configuración: {sample_count} video(s), resolución {resolution}")
    
    if output_uri:
        print(f"💾 Los videos se guardarán en: {output_uri}")
    else:
        print(f"💾 Los videos se devolverán en base64 {'y se guardarán localmente' if save_local else ''}")
    
    # Construir la URL del endpoint
    endpoint = f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT_ID}/locations/{LOCATION}/publishers/google/models/veo-3.1-generate-preview:predictLongRunning"
    
    # Preparar el payload
    payload = {
        "instances": [
            {
                "prompt": prompt
            }
        ],
        "parameters": {
            "sampleCount": sample_count,
            "resolution": resolution
        }
    }
    
    # Si se proporciona un bucket, agregarlo
    if output_uri:
        payload["parameters"]["storageUri"] = output_uri
    
    print(f"\n📤 Enviando solicitud a Vertex AI...")
    
    # Obtener credenciales usando ADC con los scopes correctos
    from google.auth import default
    from google.auth.transport.requests import Request
    import requests
    
    # Especificar los scopes necesarios para Vertex AI
    scopes = ['https://www.googleapis.com/auth/cloud-platform']
    
    # Obtener las credenciales por defecto (usa GOOGLE_APPLICATION_CREDENTIALS del .env)
    credentials, project = default(scopes=scopes)
    
    # Refrescar el token si es necesario
    if not credentials.valid:
        credentials.refresh(Request())
    
    # Obtener el token de acceso
    access_token = credentials.token
    
    # Hacer la solicitud POST
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(endpoint, headers=headers, json=payload)
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None
    
    # Obtener el operation ID
    operation_data = response.json()
    operation_name = operation_data.get("name")
    operation_id = operation_name.split("/")[-1]
    
    print(f"✅ Solicitud enviada exitosamente!")
    print(f"🆔 Operation ID: {operation_id}")
    print(f"\n⏳ Generando video... Esto puede tomar varios minutos.")
    
    return {"operation_name": operation_name, "save_local": save_local}

def verificar_estado_operacion(operation_name: str):
    """
    Verifica el estado de una operación de generación de video
    
    Args:
        operation_name: Nombre completo de la operación
    """
    
    # Construir la URL del endpoint
    endpoint = f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT_ID}/locations/{LOCATION}/publishers/google/models/veo-3.1-generate-preview:fetchPredictOperation"
    
    # Obtener credenciales usando ADC con los scopes correctos
    from google.auth import default
    from google.auth.transport.requests import Request
    import requests
    
    # Especificar los scopes necesarios para Vertex AI
    scopes = ['https://www.googleapis.com/auth/cloud-platform']
    
    # Obtener las credenciales por defecto
    credentials, project = default(scopes=scopes)
    
    # Refrescar el token si es necesario
    if not credentials.valid:
        credentials.refresh(Request())
    
    access_token = credentials.token
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "operationName": operation_name
    }
    
    response = requests.post(endpoint, headers=headers, json=payload)
    
    if response.status_code != 200:
        print(f"❌ Error al verificar estado: {response.status_code}")
        print(response.text)
        return None
    
    return response.json()

def esperar_y_obtener_video(operation_data: dict, intervalo: int = 30, output_dir: str = "./videos"):
    """
    Espera a que se complete la generación y obtiene los videos
    
    Args:
        operation_data: Diccionario con operation_name y save_local
        intervalo: Segundos entre cada verificación
        output_dir: Directorio donde guardar los videos localmente
    """
    
    operation_name = operation_data.get("operation_name")
    save_local = operation_data.get("save_local", False)
    
    print(f"\n⏳ Esperando a que se complete la generación...")
    
    while True:
        estado = verificar_estado_operacion(operation_name)
        
        if estado is None:
            print("❌ Error al verificar el estado")
            return None
        
        is_done = estado.get("done", False)
        
        if is_done:
            print("\n✅ ¡Video generado exitosamente!")
            
            # Extraer los datos de los videos
            response_data = estado.get("response", {})
            videos = response_data.get("videos", [])
            
            if videos:
                print(f"\n🎥 Videos generados ({len(videos)}):")
                
                # Crear directorio si se va a guardar localmente
                if save_local:
                    os.makedirs(output_dir, exist_ok=True)
                
                saved_files = []
                
                for i, video in enumerate(videos):
                    # Si tiene gcsUri, es de Cloud Storage
                    if "gcsUri" in video:
                        gcs_uri = video.get("gcsUri")
                        mime_type = video.get("mimeType", "video/mp4")
                        print(f"  {i+1}. {gcs_uri} ({mime_type})")
                        print(f"     💡 Descarga con: gsutil cp {gcs_uri} ./")
                    
                    # Si tiene bytesBase64Encoded, es base64
                    elif "bytesBase64Encoded" in video:
                        import base64
                        
                        video_base64 = video.get("bytesBase64Encoded")
                        mime_type = video.get("mimeType", "video/mp4")
                        extension = mime_type.split("/")[-1]
                        
                        print(f"  {i+1}. Video en base64 ({mime_type})")
                        
                        if save_local:
                            # Decodificar y guardar
                            video_bytes = base64.b64decode(video_base64)
                            timestamp = int(time.time())
                            filename = f"{output_dir}/video_{timestamp}_{i}.{extension}"
                            
                            with open(filename, "wb") as f:
                                f.write(video_bytes)
                            
                            file_size_mb = len(video_bytes) / (1024 * 1024)
                            print(f"     💾 Guardado en: {filename} ({file_size_mb:.2f} MB)")
                            saved_files.append(filename)
                
                if saved_files:
                    print(f"\n✅ {len(saved_files)} video(s) guardado(s) en: {output_dir}/")
                
                return videos
            else:
                print("⚠️ No se encontraron videos en la respuesta")
                return None
        else:
            print(f"⏳ Todavía en proceso... (verificando cada {intervalo}s)")
            time.sleep(intervalo)

if __name__ == "__main__":
    print("=" * 60)
    print("🎬 GENERADOR DE VIDEOS CON VEO 3.1")
    print("=" * 60)
    
    # ============================================
    # OPCIÓN 1: Guardar LOCALMENTE (sin bucket)
    # ============================================
    prompt = "Un hombre escuchando musica y caminando solo con un cigarrillo"
    
    print("\n💾 Modo: Guardar videos LOCALMENTE")
    
    operation_data = generar_video_texto(
        prompt=prompt,
        output_uri=None,  # ← Sin bucket = respuesta en base64
        sample_count=1,
        resolution="720p",  # ← Opciones válidas: "360p", "720p", "1080p"
        save_local=True  # ← Guardar automáticamente en ./videos/
    )
    
    if operation_data:
        videos = esperar_y_obtener_video(
            operation_data, 
            intervalo=30,
            output_dir="./videos"  # Carpeta donde se guardan los videos
        )
        
        if videos:
            print("\n🎉 ¡Proceso completado!")
    
    # ============================================
    # OPCIÓN 2: Guardar en Cloud Storage (con bucket)
    # ============================================
    # Descomenta esto si prefieres usar Cloud Storage
    """
    print("\n☁️ Modo: Guardar en Cloud Storage")
    
    output_uri = f"gs://{BUCKET_NAME}/veo-outputs/"
    
    operation_data = generar_video_texto(
        prompt=prompt,
        output_uri=output_uri,  # ← Con bucket = guardado en GCS
        sample_count=1,
        resolution="1280x720"
    )
    
    if operation_data:
        videos = esperar_y_obtener_video(operation_data, intervalo=30)
        
        if videos:
            print("\n🎉 ¡Proceso completado!")
            print("\n💡 Descarga los videos con:")
            for video in videos:
                gcs_uri = video.get("gcsUri")
                if gcs_uri:
                    filename = gcs_uri.split("/")[-1]
                    print(f"   gsutil cp {gcs_uri} ./{filename}")
    """
