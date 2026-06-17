import os
import time

try:
    from google import genai
    HAS_GENAI = True
except ImportError:
    genai = None
    HAS_GENAI = False

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

_dynamic_api_key = None
_cached_best_model = None

def set_api_key(key):
    global _dynamic_api_key, _cached_best_model
    _dynamic_api_key = key
    _cached_best_model = None # Reset cache on new key

def get_client():
    """Devuelve una tupla (cliente, tipo) donde tipo es 'gemini' o 'groq'"""
    global _dynamic_api_key
    key = _dynamic_api_key or os.environ.get("GEMINI_API_KEY")
    if key:
        key = key.strip()
        if key and key != "TU_API_KEY_AQUI":
            if key.startswith("gsk_"):
                if not HAS_GROQ: return None, "groq_missing"
                return Groq(api_key=key), "groq"
            else:
                if not HAS_GENAI:
                    return None, "genai_missing"
                try:
                    return genai.Client(api_key=key), "gemini"
                except:
                    return None, "error"
    return None, None

def validate_api_key(key):
    """Prueba la API Key haciendo una llamada real al sistema."""
    if key.startswith("gsk_"):
        if not HAS_GROQ:
            return False, "La librería 'groq' no está instalada."
        try:
            client = Groq(api_key=key)
            client.models.list()
            return True, "Conexión exitosa a Groq"
        except Exception as e:
            return False, f"Error en Groq: {str(e)}"
    else:
        if not HAS_GENAI:
            return False, "La librería 'google-genai' no está instalada."
        try:
            client = genai.Client(api_key=key)
            client.models.list(config={'page_size': 1})
            return True, "Conexión exitosa a Gemini"
        except Exception as e:
            err_msg = str(e)
            if "expired" in err_msg.lower():
                return False, "La API Key ha expirado."
            if "401" in err_msg or "invalid" in err_msg.lower():
                return False, "API Key inválida o mal escrita."
            return False, f"Error de conexión: {err_msg}"

def find_best_model():
    global _cached_best_model
    if _cached_best_model:
        return _cached_best_model
    
    key = _dynamic_api_key or os.environ.get("GEMINI_API_KEY", "")
    if key.startswith("gsk_"):
        _cached_best_model = 'llama-3.3-70b-versatile'
    else:
        _cached_best_model = 'gemini-1.5-flash'
    return _cached_best_model

def ask_assistant(prompt, context=""):
    client, c_type = get_client()
    if not client:
        if c_type == "groq_missing":
            return "Falta la librería groq. Reconstruye la aplicación."
        return "Conecta tu API de Gemini o Groq para que pueda ayudarte con todo mi poder."
    
    if c_type == "groq":
        try:
            model = find_best_model()
            completion = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": f"Contexto del usuario:\n{context}"},
                    {"role": "user", "content": prompt}
                ]
            )
            return completion.choices[0].message.content
        except Exception as e:
            if "rate limit" in str(e).lower():
                return "🧘 **Límite de cuota alcanzado en Groq**. Por favor, espera un momento."
            return f"Error en Groq: {e}"
    else:
        models_to_try = [
            'gemini-1.5-flash', 'models/gemini-1.5-flash', 'gemini-1.5-flash-001',
            'gemini-1.5-pro', 'models/gemini-1.5-pro', 'gemini-pro', 'models/gemini-pro', 'gemini-2.0-flash'
        ]
        last_err = ""
        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=f"Contexto: {context}\n\nPregunta de FER: {prompt}"
                )
                return response.text
            except Exception as e:
                last_err = str(e)
                if "404" in last_err or "not found" in last_err.lower():
                    continue
                if "429" in last_err or "RESOURCE_EXHAUSTED" in last_err:
                    return "🧘 **Límite de cuota alcanzado en Gemini**. Usa una API de Groq o espera."
                break
        return f"Error en Gemini: {last_err}"

def get_financial_forecast(finanzas):
    client, c_type = get_client()
    if not client: return "Sin predicción."
    model = find_best_model()
    fin_str = "\n".join([f"{f['tipo']}: {f['monto']} ({f['categoria']})" for f in finanzas])
    prompt = f"Analiza estos gastos de FER:\n{fin_str}\n\nPredice gastos y detecta patrones. Sé breve."
    
    try:
        if c_type == "groq":
            res = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
            return res.choices[0].message.content
        else:
            return client.models.generate_content(model=model, contents=prompt).text
    except: return "No se pudo generar el análisis financiero."

def detect_burnout(tasks_completed, hours_sleep, sessions_pomodoro):
    client, c_type = get_client()
    if not client: return None
    model = find_best_model()
    prompt = f"Analiza: {tasks_completed} tareas, {hours_sleep}h sueño, {sessions_pomodoro} pomodoros. ¿Riesgo de burnout? Una oración."
    
    try:
        if c_type == "groq":
            res = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
            return res.choices[0].message.content
        else:
            return client.models.generate_content(model=model, contents=prompt).text
    except: return None

def analyze_sentiment_with_gemini(text):
    client, c_type = get_client()
    if not client: return "Configura API Key."
    model = find_best_model()
    prompt = f"Analiza esta entrada de diario como coach: '{text}'"
    
    try:
        if c_type == "groq":
            res = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
            return res.choices[0].message.content
        else:
            return client.models.generate_content(model=model, contents=prompt).text
    except: return "Error analizando sentimiento."

def get_motivational_quote():
    client, c_type = get_client()
    if not client: return "Confía en el proceso."
    model = find_best_model()
    prompt = "Frase motivacional corta."
    
    try:
        if c_type == "groq":
            res = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
            return res.choices[0].message.content
        else:
            return client.models.generate_content(model=model, contents=prompt).text
    except: return "Hacia adelante siempre."
