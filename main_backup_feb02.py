import flet as ft
from theme import AppTheme
from components.sidebar import Sidebar
from views.dashboard import Dashboard
from views.tasks_view import TasksView
from views.journal_view import JournalView
from views.finances_view import FinancesView
from views.notebook_view import NotebookView
import traceback

def main(page: ft.Page):
    # --- App Configuration ---
    page.title = "Planificador Digital - Edición Universal"
    page.bgcolor = "#F9F7F2"
    page.padding = 0
    page.window_width = 1200
    page.window_height = 800
    
    # --- State Initialization ---
    app_theme = AppTheme("gold")
    
    # --- Content Area ---
    # We use a Column inside a Container to ensure it can expand but also has structure
    content_area = ft.Container(
        expand=True,
        padding=0, # Let views handle their padding
        bgcolor=app_theme.current.bg_main
    )

    # --- Helper Functions ---
    def show_message(message, color="green"):
        snack = ft.SnackBar(
            content=ft.Text(message, color="white"), 
            bgcolor=color,
            duration=3000
        )
        page.overlay.append(snack)
        snack.open = True
        page.update()

    page.show_message = show_message
    
    # Context holder
    ctx = {"db": None, "current_view": "dashboard"}

    def navigate_to(view_name):
        ctx["current_view"] = view_name
        print(f">>> Navegando a: {view_name}")
        
        try:
            # Lazy DB Load
            if ctx["db"] is None:
                try:
                    print(">>> Conectando DB...")
                    from database import get_session
                    ctx["db"] = get_session()
                    print(">>> DB Conectada.")
                except Exception as db_err:
                    print(f"ERROR DB: {db_err}")
            
            # Common arguments
            view_args = {
                "page": page,
                "theme": app_theme.current,
                "on_navigate": navigate_to,
                "on_back": lambda e: navigate_to("dashboard"),
                "db": ctx["db"]
            }
            
            # Switch Logic
            if view_name == "dashboard":
                new_view = Dashboard(**view_args)
            elif view_name == "tasks":
                new_view = TasksView(**view_args)
            elif view_name == "journal":
                new_view = JournalView(**view_args)
            elif view_name == "notebook":
                new_view = NotebookView(**view_args)
            elif view_name == "finances":
                new_view = FinancesView(**view_args)
            else:
                new_view = ft.Container(
                    content=ft.Text(f"Vista {view_name} en construcción", size=20, color="grey"),
                    alignment=ft.alignment.center
                )
            
            # Update Content
            content_area.content = new_view
            content_area.update()
            
        except Exception as e:
            print(f">>> Error cargando vista {view_name}: {e}")
            traceback.print_exc()
            content_area.content = ft.Column([
                ft.Text("⚠ Error cargando la vista", color="red", size=20, weight="bold"),
                ft.Text(f"Detalles: {str(e)}", color="red"),
                ft.ElevatedButton("Reintentar Dashboard", on_click=lambda e: navigate_to("dashboard"))
            ], alignment=ft.MainAxisAlignment.CENTER)
            content_area.update()

    def change_theme(color_name):
        print(f">>> Cambiando tema a: {color_name}")
        app_theme.set_theme(color_name)
        page.bgcolor = app_theme.current.bg_main
        
        # Re-update sidebar
        sidebar.theme = app_theme.current
        sidebar.bgcolor = app_theme.current.bg_surface
        sidebar.update()
        
        # Navigate to refresh current view
        navigate_to(ctx["current_view"])
        page.update()

    # --- Sidebar Initialization ---
    try:
        sidebar = Sidebar(
            page=page, 
            theme=app_theme.current, 
            on_change_view=navigate_to, 
            on_home=lambda e: navigate_to("dashboard"), 
            on_change_theme=change_theme
        )
    except Exception as e:
        page.add(ft.Text(f"Error fatal iniciando Sidebar: {e}", color="red"))
        return

    # DEBUG: Layout Visibility
    page.bgcolor = "gray" 
    sidebar.border = ft.border.all(5, "red")
    content_area.border = ft.border.all(5, "green")

    # --- Main Assembly ---
    # Simplified layout structure
    layout = ft.Row(
        controls=[
            sidebar, 
            content_area
        ],
        expand=True,
        spacing=0
    )

    page.add(layout)
    page.update()
    
    # --- Initial Navigation ---
    navigate_to("dashboard")
    page.update() # Force final update

if __name__ == "__main__":
    ft.app(target=main)
