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

_gemini_mode = {}  # key -> "studio" | "vertex" (se detecta con una llamada real)

def _gemini_client(key, mode=None):
    # Las claves "AQ." pueden ser de AI Studio o de Vertex Express: se prueba cuál sirve
    mode = mode or _gemini_mode.get(key) or "studio"
    from google.genai import types
    http = types.HttpOptions(timeout=45000)  # ms: evita hilos colgados que impiden cerrar la app
    if mode == "vertex":
        return genai.Client(vertexai=True, api_key=key, http_options=http)
    return genai.Client(api_key=key, http_options=http)

_FALLBACK_GEMINI = ['gemini-flash-latest', 'gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-2.5-flash-lite']
_gemini_models_cache = {}  # key -> lista ordenada de modelos disponibles

def _gemini_candidates(client, key):
    """Modelos Gemini de texto disponibles para esta clave, el más reciente primero."""
    if key in _gemini_models_cache:
        return _gemini_models_cache[key]
    import re
    nombres = []
    try:
        for m in client.models.list():
            n = (m.name or "").replace("models/", "")
            acciones = getattr(m, "supported_actions", None) or []
            if (n.startswith("gemini") and "flash" in n
                    and (not acciones or "generateContent" in acciones)
                    and not any(x in n for x in ("image", "tts", "live", "audio", "embedding", "thinking", "robotics", "computer", "exp", "preview"))):
                nombres.append(n)
    except Exception:
        pass
    def version(n):
        m = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
        return (float(m.group(1)) if m else 0, "lite" not in n)
    nombres = sorted(set(nombres), key=version, reverse=True)
    lista = (nombres[:4] + [f for f in _FALLBACK_GEMINI if f not in nombres]) if nombres else list(_FALLBACK_GEMINI)
    _gemini_models_cache[key] = lista
    return lista

def _is_model_unavailable(err):
    e = str(err).lower()
    return any(x in e for x in ("404", "not found", "no longer available", "503", "unavailable", "overloaded"))

def _detect_gemini_mode(key):
    """Devuelve (modo, error). Prueba AI Studio y luego Vertex Express con llamadas baratas."""
    errores = []
    for mode in (("studio", "vertex") if key.startswith("AQ.") else ("studio",)):
        try:
            client = _gemini_client(key, mode)  # referencia viva: si no, el GC cierra el cliente
            if mode == "studio":
                next(iter(client.models.list(config={'page_size': 1})), None)  # rápido (~0.4 s)
            else:
                client.models.generate_content(model=_FALLBACK_GEMINI[0], contents='ok')
            _gemini_mode[key] = mode
            return mode, None
        except Exception as e:
            errores.append(f"[{mode}] {e}")
    return None, " | ".join(errores)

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
                    if key.startswith("AQ.") and key not in _gemini_mode:
                        _detect_gemini_mode(key)
                    return _gemini_client(key), "gemini"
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
            mode, err = _detect_gemini_mode(key)
            if not mode:
                raise Exception(err)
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
        preferidos = ['llama-3.3-70b-versatile', 'openai/gpt-oss-120b',
                      'llama-3.1-8b-instant', 'openai/gpt-oss-20b']
        elegido = None
        try:
            disponibles = [m.id for m in Groq(api_key=key.strip()).models.list().data]
            elegido = next((m for m in preferidos if m in disponibles), None)
            if not elegido:
                elegido = next((m for m in disponibles
                                if not any(x in m for x in ("whisper", "guard", "tts", "orpheus"))), None)
        except Exception:
            pass
        _cached_best_model = elegido or preferidos[0]
    else:
        try:
            k = key.strip()
            c = _gemini_client(k)  # referencia viva
            _cached_best_model = _gemini_candidates(c, k)[0]
        except Exception:
            _cached_best_model = _FALLBACK_GEMINI[0]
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
        key = (_dynamic_api_key or os.environ.get("GEMINI_API_KEY", "")).strip()
        models_to_try = _gemini_candidates(client, key)
        last_err = ""
        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=f"Contexto: {context}\n\nPregunta de FER: {prompt}"
                )
                if response.text:
                    return response.text
                last_err = "Respuesta vacía del modelo"
                continue
            except Exception as e:
                last_err = str(e)
                if ("404" in last_err or "not found" in last_err.lower()
                        or "503" in last_err or "UNAVAILABLE" in last_err
                        or "overloaded" in last_err.lower()):
                    time.sleep(1)
                    continue
                if "429" in last_err or "RESOURCE_EXHAUSTED" in last_err:
                    return "🧘 **Límite de cuota alcanzado en Gemini**. Usa una API de Groq o espera."
                break
        return f"Error en Gemini: {last_err}"

def _friendly_error(err, proveedor):
    e = str(err)
    el = e.lower()
    if "429" in e or "resource_exhausted" in el or "rate limit" in el or "quota" in el:
        return f"Límite de cuota alcanzado en {proveedor}. Espera un momento e intenta de nuevo."
    if "401" in e or "403" in e or "invalid" in el or "api key" in el or "expired" in el:
        return f"La API Key de {proveedor} no es válida o expiró. Revísala en tu Perfil."
    if "timeout" in el or "timed out" in el or "connect" in el or "network" in el:
        return "Sin conexión con el servicio de IA. Revisa tu internet."
    return f"Error en {proveedor}: {e[:200]}"

def _quick_generate(prompt):
    """Genera texto con el proveedor configurado. Devuelve (ok, texto) y nunca lanza excepción."""
    try:
        client, c_type = get_client()
    except Exception as e:
        return False, f"No se pudo iniciar el cliente de IA: {e}"
    if not client:
        if c_type == "groq_missing":
            return False, "Falta la librería 'groq'. Reinstala o reconstruye la aplicación."
        if c_type == "genai_missing":
            return False, "Falta la librería 'google-genai'. Reinstala o reconstruye la aplicación."
        return False, "No hay API Key de IA configurada. Agrégala en tu Perfil (Gemini o Groq)."
    if c_type == "groq":
        try:
            model = find_best_model()
            res = client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
            txt = (res.choices[0].message.content or "").strip()
            return (True, txt) if txt else (False, "La IA devolvió una respuesta vacía.")
        except Exception as e:
            return False, _friendly_error(e, "Groq")
    key = (_dynamic_api_key or os.environ.get("GEMINI_API_KEY", "")).strip()
    last_err = "sin modelos disponibles"
    for model_name in _gemini_candidates(client, key):
        try:
            txt = (client.models.generate_content(model=model_name, contents=prompt).text or "").strip()
            if txt:
                return True, txt
            last_err = "respuesta vacía del modelo"
        except Exception as e:
            last_err = e
            if _is_model_unavailable(e):
                continue
            break
    return False, _friendly_error(last_err, "Gemini")

def get_financial_forecast(finanzas, currency=None):
    from utils.currency import CURRENCIES, DEFAULT_CURRENCY, format_money
    if not finanzas:
        return "Aún no tienes movimientos en Finanzas. Registra ingresos y gastos para obtener una predicción."
    code = currency if currency in CURRENCIES else DEFAULT_CURRENCY
    fin_str = "\n".join(
        f"{f.get('tipo', '')}: {format_money(f.get('monto', 0), code)} ({f.get('categoria') or f.get('desc') or 'sin categoría'})"
        for f in finanzas)
    prompt = (f"Analiza estos movimientos financieros de FER:\n{fin_str}\n\n"
              f"Todos los montos están en {CURRENCIES[code][1]}. Expresa cualquier cifra en esa misma moneda, "
              f"con el formato {format_money(1250.5, code)}; nunca uses otra moneda.\n"
              "Predice gastos y detecta patrones. Sé breve (máximo 5 líneas).")
    ok, txt = _quick_generate(prompt)
    return txt if ok else f"⚠️ {txt}"

def detect_burnout(tasks_completed, hours_sleep, sessions_pomodoro):
    sueno = f"{hours_sleep:.1f}h de sueño promedio" if hours_sleep else "sin registro de sueño"
    prompt = (f"Analiza la última semana: {tasks_completed} tareas completadas, {sueno}, "
              f"{sessions_pomodoro} sesiones Pomodoro. ¿Riesgo de burnout? Responde en una o dos oraciones.")
    ok, txt = _quick_generate(prompt)
    return txt if ok else f"⚠️ {txt}"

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
