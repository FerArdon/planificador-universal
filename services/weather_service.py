import requests
import os

class WeatherService:
    @staticmethod
    def get_weather(city="Tegucigalpa"):
        # Usamos wttr.in para una integración rápida sin necesidad de API Keys complejas inicialmente
        try:
            url = f"https://wttr.in/{city}?format=%C+%t"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                return response.text
            return "Clima no disponible"
        except:
            return "Error de conexión con clima"

    @staticmethod
    def get_recommendation(weather_info):
        info = weather_info.lower()
        if "rain" in info or "lluvia" in info:
            return "🌧️ Día lluvioso: Perfecto para tareas de concentración profunda y lectura."
        if "sun" in info or "soleado" in info:
            return "☀️ Día despejado: Aprovecha para actividades exteriores o reuniones dinámicas."
        return "🌤️ Clima estable: Mantén tu ritmo de trabajo habitual."
