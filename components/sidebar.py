import flet as ft
import os

# ── Iconos: ft.icons.XXX es redirigido por el patch en main.py
# al equivalente en ft.Icons.XXX (API actual de Flet 0.80+).
# NO usar strings literales ("home", "event"...) — no renderizan en Flet 0.84.
_ICO: dict  # se llena después de que ft.icons esté patcheado (import-time)

def _build_ico():
    return {
        "dashboard":     ft.icons.HOME,
        "calendar":      ft.icons.EVENT,
        "pomodoro":      ft.icons.TIMER,
        "tasks":         ft.icons.DONE_ALL,
        "journal":       ft.icons.BOOK,
        "wheel":         ft.icons.PIE_CHART,
        "achievements":  ft.icons.STAR,
        "vision_board":  ft.icons.AUTO_AWESOME,
        "finances":      ft.icons.ATTACH_MONEY,
        "stats":         ft.icons.BAR_CHART,
        "notebook":      ft.icons.NOTES,
        "notifications": ft.icons.NOTIFICATIONS,
        "profile":       ft.icons.PERSON,
        "habits":        ft.icons.CHECK_CIRCLE_OUTLINE,
        "ai_assistant":  ft.icons.SMART_TOY,
        "ai_insights":   ft.icons.INSIGHTS,
        "tutorial":      ft.icons.HELP_OUTLINE,
    }

_ICO = _build_ico()


class Sidebar(ft.Container):
    def __init__(self, page, theme, user, on_change_view, on_home, on_logout, on_change_theme):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.user = user
        self.on_change_view = on_change_view
        self.on_home = on_home
        self.on_logout = on_logout
        self.on_change_theme = on_change_theme

        self.width = 280
        self.bgcolor = theme["bg_light"]
        self.padding = 20

        sections = [
            {"title": "PRODUCTIVIDAD", "items": [
                {"icon": _ICO["dashboard"],  "text": "Dashboard",  "view": "dashboard"},
                {"icon": _ICO["calendar"],   "text": "Calendario", "view": "calendar"},
                {"icon": _ICO["pomodoro"],   "text": "Pomodoro",   "view": "pomodoro"},
                {"icon": _ICO["tasks"],      "text": "Tareas",     "view": "tasks"},
            ]},
            {"title": "CRECIMIENTO", "items": [
                {"icon": _ICO["journal"],       "text": "Diario",       "view": "journal"},
                {"icon": _ICO["wheel"],         "text": "Rueda Vida",   "view": "wheel"},
                {"icon": _ICO["habits"],        "text": "Hábitos",      "view": "habits"},
                {"icon": _ICO["achievements"],  "text": "Logros",       "view": "achievements"},
                {"icon": _ICO["vision_board"],  "text": "Visión",       "view": "vision_board"},
            ]},
            {"title": "ASISTENTE IA", "items": [
                {"icon": _ICO["ai_assistant"],  "text": "Chat con IA",         "view": "ai_assistant"},
                {"icon": _ICO["ai_insights"],   "text": "Inteligencia Predictiva", "view": "ai_insights"},
            ]},
            {"title": "GESTIÓN", "items": [
                {"icon": _ICO["finances"],  "text": "Finanzas",      "view": "finances"},
                {"icon": _ICO["stats"],     "text": "Estadísticas",  "view": "stats"},
                {"icon": _ICO["notebook"],  "text": "Notas",         "view": "notebook"},
            ]},
            {"title": "SISTEMA", "items": [
                {"icon": _ICO["notifications"], "text": "Notificaciones", "view": "notifications"},
                {"icon": _ICO["profile"],       "text": "Mi Perfil",      "view": "profile"},
                {"icon": _ICO["tutorial"],      "text": "Tutorial de Uso", "view": "tutorial"},
            ]},
        ]

        menu_content = []
        for section in sections:
            menu_content.append(
                ft.Container(
                    content=ft.Text(
                        section["title"], size=10, weight="bold",
                        color=theme["text_secondary"]
                    ),
                    padding=ft.padding.only(top=15, left=15, bottom=5)
                )
            )
            for item in section["items"]:
                btn = ft.Container(
                    content=ft.Row([
                        ft.Icon(item["icon"], color=theme["primary"], size=18),
                        ft.Text(
                            item["text"], color=theme["text_primary"],
                            size=13, weight=ft.FontWeight.W_400
                        ),
                    ], spacing=12),
                    padding=ft.padding.symmetric(horizontal=15, vertical=8),
                    border_radius=8,
                    on_click=lambda e, v=item["view"]: self.on_change_view(v),
                    ink=True,
                )
                menu_content.append(btn)

        scrollable_menu = ft.Column(
            controls=menu_content,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=0,
        )

        # User Profile Section
        user_info = ft.Container(
            content=ft.Row([
                ft.CircleAvatar(
                    content=ft.Text(self.user.username[0].upper() if self.user else "U"),
                    bgcolor=theme["primary"],
                    color="black",
                    radius=16,
                ),
                ft.Column([
                    ft.Text(
                        self.user.full_name if self.user else "Usuario",
                        size=14, weight="bold", color=theme["text_primary"],
                        overflow=ft.TextOverflow.ELLIPSIS
                    ),
                    ft.Text(
                        f"@{self.user.username}" if self.user else "@user",
                        size=11, color=theme["text_secondary"]
                    ),
                ], spacing=0, expand=True),
            ], spacing=10),
            padding=10,
            bgcolor=theme["bg_medium"],
            border_radius=10,
        )

        # Logout Button
        logout_btn = ft.Container(
            content=ft.Row([
                ft.Icon(ft.icons.EXIT_TO_APP, color=theme["error"], size=20),
                ft.Text("Cerrar Sesión", color=theme["error"], size=14, weight=ft.FontWeight.W_500),
            ], spacing=15),
            padding=ft.padding.symmetric(horizontal=15, vertical=12),
            border_radius=8,
            on_click=lambda _: self.on_logout(),
            ink=True,
        )

        # Logo/Header
        header = ft.Container(
            content=ft.Column([
                ft.Image(src="logo.png", width=44, height=44, fit=ft.BoxFit.CONTAIN),
                ft.Text("Praxis", size=20, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
                ft.Text("De la intención a la acción.", size=10, italic=True, color=theme["text_secondary"], text_align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
            padding=None,
            on_click=lambda _: self.on_home(None),
        )

        self.content = ft.Column([
            header,
            ft.Container(height=5),
            ft.Divider(color=theme["bg_medium"], height=1),
            ft.Container(height=10),
            user_info,
            ft.Container(height=5),
            scrollable_menu,
            ft.Divider(color=theme["bg_medium"], height=1),
            logout_btn,
        ], spacing=0)
