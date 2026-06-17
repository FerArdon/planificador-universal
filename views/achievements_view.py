import flet as ft
from database import Logro, LogroUsuario, User, get_session

class AchievementsView(ft.Container):
    def __init__(self, page, theme, user, on_navigate, on_back, db):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.user = user
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.db = db
        
        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30
        self.scroll = ft.ScrollMode.AUTO

        self._init_ui()

    def _init_ui(self):
        # User Stats Summary
        self.level_text = ft.Text(f"Nivel {self.user.level}", size=24, weight="bold", color=self.theme["primary"])
        self.xp_text = ft.Text(f"{self.user.xp} XP acumulados", color=self.theme["text_secondary"])
        
        # XP Progress bar (Next level)
        import math
        current_lvl_base = 100 * ((self.user.level - 1) ** 2)
        next_lvl_base = 100 * (self.user.level ** 2)
        progress = (self.user.xp - current_lvl_base) / (next_lvl_base - current_lvl_base) if next_lvl_base > current_lvl_base else 1.0
        
        self.xp_bar = ft.ProgressBar(value=progress, color=self.theme["primary"], bgcolor=self.theme["bg_medium"], height=10)

        # Achievement Grid
        self.achievements_grid = ft.GridView(
            expand=True,
            runs_count=5,
            max_extent=200,
            child_aspect_ratio=1.0,
            spacing=20,
            run_spacing=20,
        )
        self.cargar_logros()

        self.content = ft.Column([
            ft.Row([
                ft.IconButton(ft.icons.ARROW_BACK, on_click=self.on_back, icon_color=self.theme["primary"]),
                ft.Text("Sala de Trofeos", size=28, weight="bold", color=self.theme["text_primary"]),
            ]),
            ft.Container(height=20),
            ft.Container(
                content=ft.Column([
                    self.level_text,
                    self.xp_text,
                    ft.Container(height=5),
                    self.xp_bar,
                    ft.Text(f"Siguiente nivel: {next_lvl_base} XP", size=11, color=self.theme["text_secondary"]),
                ]),
                bgcolor=self.theme["bg_medium"],
                padding=25,
                border_radius=15,
            ),
            ft.Container(height=30),
            ft.Text("Logros y Medallas", size=20, weight="bold", color=self.theme["text_primary"]),
            ft.Container(height=10),
            self.achievements_grid,
        ])

    def cargar_logros(self):
        self.achievements_grid.controls.clear()
        all_logros = self.db.query(Logro).all()
        user_logros_ids = [lu.logro_id for lu in self.db.query(LogroUsuario).filter(LogroUsuario.user_id == self.user.id).all()]
        
        for l in all_logros:
            unlocked = l.id in user_logros_ids
            self.achievements_grid.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(l.icono or "star", color=self.theme["primary"] if unlocked else self.theme["bg_dark"], size=40),
                        ft.Text(l.nombre, weight="bold", size=14, text_align="center", color=self.theme["text_primary"] if unlocked else self.theme["text_secondary"]),
                        ft.Text(l.descripcion, size=10, text_align="center", color=self.theme["text_secondary"], overflow=ft.TextOverflow.ELLIPSIS),
                    ], alignment="center", spacing=5),
                    bgcolor=self.theme["bg_medium"] if unlocked else "rgba(255,255,255,0.05)",
                    border_radius=15,
                    padding=15,
                    border=ft.border.all(2, self.theme["primary"] if unlocked else "transparent"),
                    tooltip=l.descripcion
                )
            )
