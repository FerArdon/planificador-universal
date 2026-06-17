from google import genai
import os

def check_models():
    # Intentar obtener llave de almacenamiento si existe (simulado) o env
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print(" No se encontró API_KEY en el entorno.")
        return

    client = genai.Client(api_key=key)
    print("--- LISTA DE MODELOS DISPONIBLES ---")
    try:
        for model in client.models.list():
            print(f"Modelo: {model.name} | Soporta: {model.supported_methods}")
    except Exception as e:
        print(f" Error al listar modelos: {e}")

if __name__ == "__main__":
    check_models()
