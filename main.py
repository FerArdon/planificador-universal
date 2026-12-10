import os
import sys

# Los print() con emojis fallan con la codificación cp1252 de Windows (o sin consola).
for _name in ("stdout", "stderr"):
    _s = getattr(sys, _name)
    if _s is None:
        setattr(sys, _name, open(os.devnull, "w", encoding="utf-8"))
    else:
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

import flet as ft

# ── Patch de compatibilidad de iconos ────────────────────────────────────────
# En Flet 0.80+ la API de íconos cambió:
#   ANTES: ft.icons.HOME  (módulo con atributos, deprecado)
#   AHORA: ft.Icons.HOME  (capital I, enum actual)
# Este parche redirige ft.icons.XXX → ft.Icons.XXX automáticamente.
class _IconsFallback:
    """Redirige ft.icons.XXX → ft.Icons.XXX (API actual de Flet 0.80+)."""
    def __getattr__(self, name: str):
        try:
            return getattr(ft.Icons, name)          # ft.Icons.HOME, etc.
        except AttributeError:
            return name.lower()                      # fallback: string

ft.icons = _IconsFallback()
# ─────────────────────────────────────────────────────────────────────────────

from theme import AppTheme
from components.sidebar import Sidebar
from utils.snack import show_snack
from views.dashboard import Dashboard
from views.tasks_view import TasksView
from views.journal_view import JournalView
from views.finances_view import FinancesView
from views.notebook_view import NotebookView
from views.activation_view import ActivationView
import license_manager
from views.login_view import LoginView
from views.register_view import RegisterView
from views.password_recovery_view import PasswordRecoveryView
from views.profile_view import ProfileView
from views.notifications_view import NotificationCenterView
from views.calendar_view import CalendarView
from views.stats_view import StatsView
from views.wheel_of_life_view import WheelOfLifeView
from views.pomodoro_view import PomodoroView
from views.achievements_view import AchievementsView
from views.vision_board import VisionBoardView
from views.habits_view import HabitsView
from views.ai_assistant_view import AIAssistantView
from views.ai_insights_view import AIInsightsView
from views.tutorial_view import TutorialView
from services.notification_service import NotificationService
from services.gamification_service import GamificationService
from ai_core import set_api_key
from database import User, get_session, init_db, create_backup
from components.command_palette import CommandPalette
from components.onboarding import OnboardingTour
from utils import local_storage
import traceback
import asyncio


def main(page: ft.Page):
    # Configuración base
    page.title = "Praxis"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.SYSTEM
    # Ícono de la ventana
    try:
        page.window.icon = "icon.ico"
    except Exception:
        pass
    try:
        page.window.maximized = True
    except Exception:
        pass

    # Inicializar tema
    def _system_theme_name():
        return "light" if page.platform_brightness == ft.Brightness.LIGHT else "dark"

    def _resolve_theme(mode=None):
        # mode: "system" | "light" | "dark" (preferencia guardada por el usuario)
        mode = mode or local_storage.get("theme_mode") or "system"
        return mode if mode in ("light", "dark") else _system_theme_name()

    app_theme = AppTheme(_resolve_theme())
    theme = app_theme.current
    page.bgcolor = theme["bg_dark"]

    state = {
        "user":         None,
        "db":           None,
        "notif_service": None,
        "theme":        theme,
        "app_theme":    app_theme,
        "current_view": "dashboard",
    }

    # Área de contenido y Sidebar
    content_area      = ft.Column(expand=True, spacing=0)
    sidebar_container = ft.Container()

    # Inicializar base de datos
    try:
        init_db(timeout=5.0)
        state["db"] = get_session()
        print("✅ Base de datos inicializada correctamente")
    except Exception as e:
        print(f"⚠️ Error al inicializar DB: {e}")
        page.add(ft.Text(f"Error de DB: {e}", color="red"))
        return

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers de navegación / tema / sesión
    # ─────────────────────────────────────────────────────────────────────────

    def change_theme(theme_name):
        if theme_name in ("system", "light", "dark"):
            local_storage.set("theme_mode", theme_name)
            theme_name = _resolve_theme(theme_name)
        state["app_theme"].change_theme(theme_name)
        state["theme"] = state["app_theme"].current
        page.bgcolor = state["theme"]["bg_dark"]
        if state["user"]:
            build_app_layout()
            navigate_to(state["current_view"])
        else:
            page.update()

    def on_system_theme_change(e):
        name = _resolve_theme()
        if name != state["app_theme"].current_name:
            change_theme(name)

    page.on_platform_brightness_change = on_system_theme_change

    def logout():
        # Detener servicio de notificaciones antes de limpiar sesión
        if state["notif_service"]:
            state["notif_service"].stop()
            state["notif_service"] = None
        local_storage.remove("user_id")
        state["user"] = None
        show_auth_flow()

    def on_auth_success(user):
        state["user"] = user
        local_storage.set("user_id", user.id)

        # Cargar API Key si existe
        stored_key = local_storage.get("GEMINI_API_KEY")
        if stored_key:
            print(f"🔑 Llave cargada de almacenamiento: {stored_key[:5]}...")
            set_api_key(stored_key)

        # ── FIX: constructor con args correctos + arrancar el loop ───────────
        state["notif_service"] = NotificationService(
            page, user, state, navigate_to
        )
        page.run_task(state["notif_service"].start)
        # ─────────────────────────────────────────────────────────────────────

        # Ejecutar Backup Diario al iniciar
        create_backup()

        # Paleta de Comandos Global
        command_palette = CommandPalette(page, state["theme"], execute_command)
        page.overlay.append(command_palette)

        # Atajos de Teclado Globales
        def on_keyboard(e: ft.KeyboardEvent):
            if e.ctrl and e.key == "K":
                command_palette.show()
            elif e.ctrl and e.key == "N":
                navigate_to("tasks")
            elif e.ctrl and e.key == "D":
                navigate_to("dashboard")
            elif e.ctrl and e.key == "Z":
                toggle_zen_mode()
            elif e.key == "Escape":
                command_palette.visible = False
                if onboarding.visible:
                    finish_tour()
                    onboarding.visible = False
                page.update()

        page.on_keyboard_event = on_keyboard

        def toggle_zen_mode():
            state["zen_mode"] = not state.get("zen_mode", False)
            sidebar_container.visible = not state["zen_mode"]
            page.update()
            show_snack(page, ft.SnackBar(
                content=ft.Text(
                    f"Modo Zen {'activado' if state['zen_mode'] else 'desactivado'}. Ctrl+Z para cambiar."
                )
            ))

        # Tutorial de Bienvenida
        def finish_tour():
            local_storage.set("first_run_complete", True)
            navigate_to("dashboard")

        onboarding = OnboardingTour(page, state["theme"], finish_tour)
        page.overlay.append(onboarding)

        if not local_storage.get("first_run_complete"):
            onboarding.start()

        # Inicializar Logros
        GamificationService.initialize_achievements()

        build_app_layout()
        navigate_to("dashboard")

    # ─────────────────────────────────────────────────────────────────────────
    # Navegación entre vistas
    # ─────────────────────────────────────────────────────────────────────────

    def navigate_to(view_name):
        print(f"🧭 Navegando a: {view_name}")
        state["current_view"] = view_name

        try:
            view_args = {
                "page":        page,
                "theme":       state["theme"],
                "on_navigate": navigate_to,
                "on_back":     lambda e: navigate_to("dashboard"),
                "db":          state["db"],
            }

            # Sin usuario → solo login/register/recuperar
            if not state["user"]:
                if view_name == "register":
                    new_view = RegisterView(
                        page, state["theme"], on_auth_success,
                        lambda: navigate_to("login")
                    )
                elif view_name == "recover":
                    new_view = PasswordRecoveryView(
                        page, state["theme"],
                        lambda: navigate_to("login")
                    )
                else:
                    new_view = LoginView(
                        page, state["theme"], on_auth_success,
                        lambda: navigate_to("register"),
                        on_go_to_recover=lambda: navigate_to("recover"),
                    )
                content_area.controls.clear()
                content_area.controls.append(new_view)
                page.update()
                return

            # Vistas autenticadas
            view_args["user"] = state["user"]

            view_map = {
                "dashboard":    lambda: Dashboard(**view_args),
                "tasks":        lambda: TasksView(**view_args),
                "journal":      lambda: JournalView(**view_args),
                "notebook":     lambda: NotebookView(**view_args),
                "finances":     lambda: FinancesView(**view_args),
                "calendar":     lambda: CalendarView(**view_args),
                "stats":        lambda: StatsView(**view_args),
                "wheel":        lambda: WheelOfLifeView(**view_args),
                "pomodoro":     lambda: PomodoroView(**view_args),
                "achievements":  lambda: AchievementsView(**view_args),
                "vision_board":  lambda: VisionBoardView(**view_args),
                "habits":        lambda: HabitsView(**view_args),
                "ai_assistant":  lambda: AIAssistantView(**view_args),
                "ai_insights":   lambda: AIInsightsView(**view_args),
                "notifications": lambda: NotificationCenterView(**view_args),
                "profile":      lambda: ProfileView(on_change_theme=change_theme, **view_args),
                "tutorial":     lambda: TutorialView(**view_args),
            }

            if view_name in view_map:
                new_view = view_map[view_name]()
            else:
                new_view = ft.Container(
                    content=ft.Text(f"Vista '{view_name}' no encontrada", color="red"),
                    padding=20
                )

            content_area.controls.clear()
            content_area.controls.append(new_view)
            page.update()

        except Exception as e:
            print(f"❌ Error al cargar vista '{view_name}': {e}")
            traceback.print_exc()          # ← muestra el stack trace completo
            error_trace = traceback.format_exc()
            content_area.controls.clear()
            content_area.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.icons.ERROR_OUTLINE, color="red", size=60),
                        ft.Text("Error al cargar vista", size=24, weight="bold", color="red"),
                        ft.Text(f"Error: {str(e)}", color="white"),
                        ft.Button(
                            "Reintentar",
                            on_click=lambda _: navigate_to(view_name)
                        ),
                    ], horizontal_alignment="center"),
                    expand=True, padding=30
                )
            )
            page.update()

    # ─────────────────────────────────────────────────────────────────────────
    # Paleta de comandos
    # ─────────────────────────────────────────────────────────────────────────

    def execute_command(cmd):
        parts  = cmd.strip().split(" ")
        action = parts[0].lower()

        if action == "/nav":
            if len(parts) > 1:
                navigate_to(parts[1])
        elif action == "/tema":
            if len(parts) > 1:
                change_theme(parts[1])
        elif action == "/export":
            show_snack(page, ft.SnackBar(
                content=ft.Text(f"Exportando datos a {parts[1] if len(parts) > 1 else 'archivo'}...")
            ))
        elif action == "/tarea":
            show_snack(page, ft.SnackBar(
                content=ft.Text(f"Nueva tarea: {' '.join(parts[1:])}")
            ))

    # ─────────────────────────────────────────────────────────────────────────
    # Layout
    # ─────────────────────────────────────────────────────────────────────────

    def build_app_layout():
        sidebar = Sidebar(
            page=page,
            theme=state["theme"],
            user=state["user"],
            on_change_view=navigate_to,
            on_home=lambda e: navigate_to("dashboard"),
            on_logout=logout,
            on_change_theme=change_theme,
        )
        sidebar_container.content = sidebar

        layout = ft.Row(
            controls=[
                sidebar_container,
                ft.Container(
                    content=content_area,
                    expand=True,
                    bgcolor=state["theme"]["bg_dark"]
                ),
            ],
            expand=True,
            spacing=0,
        )
        # ── FIX: usar controls.append en vez de page.add() para evitar un
        # page.update() prematuro antes de que content_area tenga contenido.
        # El único page.update() real ocurre dentro de navigate_to().
        page.controls.clear()
        page.controls.append(layout)

    def show_auth_flow():
        page.controls.clear()
        page.controls.append(ft.Container(content=content_area, expand=True))
        navigate_to("login")

    # ─────────────────────────────────────────────────────────────────────────
    # Arranque: sesión persistente o flujo de login
    # ─────────────────────────────────────────────────────────────────────────

    def start_app():
        stored_user_id = local_storage.get("user_id")
        if stored_user_id:
            user = state["db"].query(User).filter(User.id == stored_user_id).first()
            if user:
                state["user"] = user

                # Cargar API Key guardada
                stored_key = local_storage.get("GEMINI_API_KEY")
                if stored_key:
                    set_api_key(stored_key)

                # ── FIX: constructor con args correctos + arrancar el loop ────────
                state["notif_service"] = NotificationService(
                    page, user, state, navigate_to
                )
                page.run_task(state["notif_service"].start)
                # ──────────────────────────────────────────────────────────────────

                GamificationService.initialize_achievements()
                build_app_layout()
                navigate_to("dashboard")
            else:
                show_auth_flow()
        else:
            show_auth_flow()


    def show_activation():
        page.controls.clear()
        page.controls.append(ft.Container(content=content_area, expand=True))
        content_area.controls.clear()
        content_area.controls.append(
            ActivationView(page, state["theme"], start_app)
        )
        page.update()

    if license_manager.is_activated():
        start_app()
    else:
        show_activation()


if __name__ == "__main__":
    _base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    ft.run(main, assets_dir=os.path.join(_base, "assets"))
    # Al cerrar la ventana, salir ya: hilos de red pendientes (IA) dejarían el proceso colgado
    sys.stdout.flush()
    os._exit(0)
