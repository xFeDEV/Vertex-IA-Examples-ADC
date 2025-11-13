# Pruebas con Google Generative AI (Vertex AI)

Proyecto para probar diferentes modelos de Google Generative AI usando Application Default Credentials (ADC).

## 📋 Requisitos

- Python 3.12+
- Cuenta de Google Cloud Platform
- Credenciales de servicio (archivo JSON)

## 🚀 Configuración

### 1. Clonar el repositorio

```bash
git clone <tu-repositorio>
cd pruebas
```

### 2. Crear entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate  # En Linux/Mac
# .venv\Scripts\activate   # En Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo de ejemplo y configura tus credenciales:

```bash
cp .env.example .env
```

Edita `.env` con tus valores:

```env
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_APPLICATION_CREDENTIALS=/ruta/completa/a/tu/credenciales.json
GOOGLE_CLOUD_PROJECT=tu-proyecto-gcp
GOOGLE_CLOUD_LOCATION=us-central1
```

### 5. Obtener credenciales de Google Cloud

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea o selecciona un proyecto
3. Habilita Vertex AI API
4. Crea una cuenta de servicio y descarga el archivo JSON de credenciales
5. Coloca el archivo JSON en el directorio del proyecto

## 📝 Scripts disponibles

### `pruebas.py`

Prueba el modelo **Gemini 2.5 Pro** con medición de tiempo.

```bash
python3 pruebas.py
```

### `prueba_flash_lite.py`

Prueba el modelo **Gemini 2.5 Flash-Lite Preview** (más rápido).

```bash
python3 prueba_flash_lite.py
```

### `generar_video.py`

Genera videos usando **Veo 3.1** desde descripciones de texto.

```bash
python3 generar_video.py
```

**Configuración:**

- Los videos se guardan automáticamente en `./videos/`
- No requiere bucket de Cloud Storage (usa respuesta base64)
- Edita el prompt en la línea 234

## 🎯 Modelos disponibles

| Modelo                | Script                 | Características                       |
| --------------------- | ---------------------- | ------------------------------------- |
| Gemini 2.5 Pro        | `pruebas.py`           | Máxima calidad, razonamiento profundo |
| Gemini 2.5 Flash-Lite | `prueba_flash_lite.py` | Baja latencia, ~7x más rápido         |
| Veo 3.1               | `generar_video.py`     | Generación de videos desde texto      |

## ⚙️ Cómo funciona ADC

El proyecto usa **Application Default Credentials (ADC)**:

1. `load_dotenv()` carga las variables del archivo `.env`
2. Las variables se establecen como variables de entorno del sistema
3. El SDK de Google automáticamente las detecta y usa

No necesitas pasar las credenciales manualmente en el código.

## 📊 Medición de rendimiento

Todos los scripts miden y muestran:

- ⏱️ Tiempo de respuesta en segundos
- 📈 Tiempo en milisegundos
- 📝 Respuesta completa del modelo

## ⚠️ Notas importantes

- **Nunca subas el archivo `.env` ni los archivos `.json` de credenciales a Git**
- Los modelos preview pueden tener limitaciones de cuota
- La generación de videos puede tomar varios minutos
- Veo 3.1 solo funciona en la región `us-central1`
- Flash-Lite requiere `location="global"`

## 📄 Licencia

MIT
