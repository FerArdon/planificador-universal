import flet as ft
from views.dashboard import Dashboard
from database import get_session
from theme import AppTheme
import datetime

def main(page: ft.Page):
    page.title = "Planificador - Test"
    db = get_session()
    app_theme = AppTheme(palette_name="gold") 
    
    common_args = {
        "page": page, 
        "theme": app_theme.current, 
        "on_navigate": lambda x: print(f"Navigate to {x}"), 
        "on_back": lambda x: print("Back"), 
        "db": db
    }

    print("Cargando Dashboard...", flush=True)
    content = Dashboard(**common_args)
    
    page.add(content)
    print("Dashboard añadido a la página.", flush=True)

if __name__ == "__main__":
    ft.app(target=main)
