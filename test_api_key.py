from google import genai
import os
import sys

def test_key():
    # Intenta leer del entorno o pide al usuario
    key = os.environ.get("GEMINI_API_KEY")
    if not key or key == "TU_API_KEY_AQUI":
        print("\n--- TEST DE API KEY ---")
        key = input("Pega tu API Key aqui para probarla: ").strip()

    print(f"\nProbando llave: {key[:4]}...{key[-4:]}")
    
    try:
        client = genai.Client(api_key=key)
        # Una llamada de prueba real
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents="Di 'OK' si funcionas."
        )
        print("\n ¡EXITO! Google respondio:")
        print(f"-> {response.text}")
    except Exception as e:
        print("\n FALLO TOTAL:")
        print(str(e))
        print("\nCONSEJO: Si la llave es nueva y sale este error, intenta generar una en un proyecto nuevo en AI Studio.")

if __name__ == "__main__":
    test_key()
