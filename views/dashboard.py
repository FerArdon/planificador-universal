import flet as ft
from datetime import datetime, timedelta
import random
import calendar

class Dashboard(ft.Container):
    def __init__(self, page, theme, on_navigate, on_back, db, user):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.on_navigate = on_navigate
        self.db = db
        self.user = user

        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30
        self.scroll = ft.ScrollMode.AUTO

        self._load_data()
        self._build_ui()

    def _load_data(self):
        from database import Tarea, Finanza

        self.todas_tareas = self.db.query(Tarea).filter(Tarea.user_id == self.user.id).all()
        self.tareas_pendientes = [t for t in self.todas_tareas if not t.completada]
        self.tareas_completadas = [t for t in self.todas_tareas if t.completada]

        self.proxima_tarea = None
        if self.tareas_pendientes:
            self.proxima_tarea = min(self.tareas_pendientes, key=lambda x: x.prioridad or 3)

        self.streak = 0  # Hábitos eliminados

        frases = [
            "El éxito es la suma de pequeños esfuerzos repetidos día tras día.",
            "No cuentes los días, haz que los días cuenten.",
            "Tu único límite es tu mente.",
            "La disciplina es el puente entre metas y logros.",
            "Hazlo ahora. A veces 'después' se convierte en 'nunca'.",
            "La productividad no es ser ocupado, es ser efectivo.",
        ]
        self.frase = random.choice(frases)

    # ── CORRECCIÓN: _build_ui ahora construye TODO el UI y asigna self.content ──
    def _build_ui(self):
        # --- HEADER ---
        header = ft.Row([
            ft.Column([
                ft.Text(
                    f"¡Hola, {self.user.full_name.split()[0]}! 👋",
                    size=32, weight="bold", color=self.theme["text_primary"]
                ),
                ft.Text(
                    datetime.now().strftime("%A, %d de %B de %Y"),
                    color=self.theme["text_secondary"]
                ),
            ], spacing=5, expand=True),
            ft.Row([
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.icons.LOCAL_FIRE_DEPARTMENT, color="orange"),
                        ft.Text(f"{self.streak} DÍAS", weight="bold", color="orange"),
                    ], spacing=5),
                    padding=ft.padding.all(10),
                    bgcolor=self.theme["bg_medium"],
                    border_radius=10,
                ),
                ft.Container(width=10),
                ft.IconButton(
                    ft.icons.REFRESH,
                    tooltip="Actualizar Dashboard",
                    on_click=lambda _: self.refresh_data()
                ),
            ])
        ], alignment="spaceBetween")

        # --- BOTONES ACCESO RÁPIDO ---
        quick_actions = ft.Row([
            self._quick_btn("Tarea",  ft.icons.ADD_TASK,      "tasks",    self.theme["primary"]),
            self._quick_btn("Dinero", ft.icons.ATTACH_MONEY,  "finances", self.theme["info"]),
            self._quick_btn("Diario", ft.icons.BOOK,          "journal",  self.theme["success"]),
            self._quick_btn("Nota",   ft.icons.NOTE_ADD,      "notebook", self.theme["accent"]),
        ], spacing=15, scroll=ft.ScrollMode.HIDDEN)

        # --- COLUMNA IZQUIERDA ---
        left_col = ft.Column([
            # Frase del día
            ft.Container(
                content=ft.Row([
                    ft.Icon(ft.icons.FIBER_SMART_RECORD, color=self.theme["primary"]),
                    ft.Text(
                        self.frase, italic=True,
                        color=self.theme["text_primary"], expand=True, size=15
                    ),
                ], spacing=15),
                padding=25,
                bgcolor=self.theme["bg_medium"],
                border_radius=15,
                border=ft.border.all(1, "rgba(255,255,255,0.05)")
            ),
            ft.Container(height=10),
            # Gráfico productividad + tarea foco
            ft.Row([
                self._build_card("Balance de Tareas", self._build_productive_chart(), width=350),
                self._build_card("Trabajar ahora",    self._build_focus_widget(),     expand=True),
            ], spacing=20),
            # Resumen semanal
            self._build_card("Rendimiento Semanal", self._build_weekly_summary(), expand=True),
        ], expand=True, spacing=20)

        # --- COLUMNA DERECHA ---
        right_col = ft.Column([
            self._build_card("Calendario",   self._build_mini_calendar(),   width=300),
            self._build_card("Clima y Enfoque", self._build_weather_widget(), width=300),
            self._build_card(
                "Salud Hoy",
                ft.Column([
                    self._stat_line(ft.icons.WATER_DROP, "Agua",  "6/8 vasos", "blue"),
                    self._stat_line(ft.icons.BEDTIME,     "Sueño", "7.5 hrs",   "purple"),
                ], spacing=15),
                width=300
            ),
        ], width=300, spacing=20)

        # ── Layout final: se asigna self.content ──────────────────────────────
        self.content = ft.Column([
            header,
            ft.Container(height=10),
            quick_actions,
            ft.Container(height=10),
            ft.Row([left_col, right_col],
                   alignment="start",
                   vertical_alignment="start",
                   spacing=30),
        ], spacing=0)

    # ── refresh_data solo recarga datos y reconstruye el UI ──────────────────
    def refresh_data(self):
        self._load_data()
        self._build_ui()
        self._pg.update()

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _quick_btn(self, text, icon, view, color):
        return ft.Container(
            content=ft.Row([
                ft.Icon(icon, color="black", size=18),
                ft.Text(text, color="black", weight="bold"),
            ], spacing=8),
            padding=ft.padding.symmetric(horizontal=20, vertical=12),
            bgcolor=color,
            border_radius=12,
            on_click=lambda _: self.on_navigate(view),
            ink=True,
        )

    def _build_card(self, title, content, width=None, expand=False):
        return ft.Container(
            content=ft.Column([
                ft.Text(title, size=16, weight="bold", color=self.theme["primary"]),
                ft.Container(height=5),
                content,
            ], spacing=0),
            bgcolor=self.theme["bg_medium"],
            padding=20,
            border_radius=15,
            width=width,
            expand=expand,
            border=ft.border.all(1, "rgba(255,255,255,0.05)")
        )

    def _build_productive_chart(self):
        total = len(self.todas_tareas)
        comp  = len(self.tareas_completadas)
        pend  = len(self.tareas_pendientes)

        if total == 0:
            return ft.Container(
                content=ft.Text("No hay tareas registradas", color=self.theme["text_secondary"]),
                padding=20
            )

        porcentaje = (comp / total) if total > 0 else 0
        
        return ft.Row([
            ft.Stack([
                ft.ProgressRing(
                    value=porcentaje,
                    color=self.theme["success"],
                    bgcolor=self.theme["error"],
                    stroke_width=15,
                    width=100, height=100,
                ),
                ft.Container(
                    content=ft.Text(f"{int(porcentaje*100)}%", size=18, weight="bold", color=self.theme["text_primary"]),
                    alignment=ft.Alignment(0, 0),
                    width=100, height=100,
                )
            ]),
            ft.Column([
                ft.Row([ft.Container(width=10, height=10, bgcolor=self.theme["success"], border_radius=5), ft.Text(f"Hecho: {comp}", size=12)]),
                ft.Row([ft.Container(width=10, height=10, bgcolor=self.theme["error"],   border_radius=5), ft.Text(f"Pend:  {pend}",  size=12)]),
            ], spacing=5),
        ], alignment="center", spacing=30)

    def _build_focus_widget(self):
        if not self.proxima_tarea:
            return ft.Container(
                content=ft.Text("¡Todo al día! Relájate un poco.", color=self.theme["text_secondary"]),
                padding=20
            )

        return ft.Container(
            content=ft.Row([
                ft.Container(
                    content=ft.Icon(ft.icons.ROCKET_LAUNCH, color="white"),
                    width=50, height=50,
                    bgcolor=self.theme["primary"], border_radius=25
                ),
                ft.Column([
                    ft.Text(self.proxima_tarea.titulo, size=18, weight="bold",
                            color=self.theme["text_primary"]),
                    ft.Text(
                        f"Prioridad: {'ALTA' if self.proxima_tarea.prioridad == 1 else 'MEDIA'}",
                        color=self.theme["accent"], size=13
                    ),
                ], spacing=2, expand=True),
                ft.IconButton(
                    ft.icons.CHECK_CIRCLE_OUTLINE,
                    icon_color=self.theme["success"],
                    on_click=lambda _: self.toggle_task_dashboard(self.proxima_tarea)
                ),
            ], spacing=15),
            padding=10
        )

    def toggle_task_dashboard(self, task):
        task.completada = True
        self.db.commit()
        self._load_data()
        self._build_ui()
        self.update()

    def _build_mini_calendar(self):
        now = datetime.now()
        cal = calendar.monthcalendar(now.year, now.month)

        days_header = ft.Row([
            ft.Text(d, size=10, color=self.theme["text_secondary"], width=30, text_align="center")
            for d in ["L", "M", "M", "J", "V", "S", "D"]
        ], spacing=5)

        rows = [days_header]
        for week in cal:
            cells = []
            for day in week:
                if day == 0:
                    cells.append(ft.Container(width=30, height=30))
                else:
                    is_today = (day == now.day)
                    cells.append(ft.Container(
                        content=ft.Text(str(day), size=11,
                                        color="black" if is_today else self.theme["text_primary"]),
                        width=30, height=30,
                        bgcolor=self.theme["primary"] if is_today else "transparent",
                        border_radius=15,
                        alignment=ft.Alignment(0, 0)
                    ))
            rows.append(ft.Row(cells, spacing=5))

        return ft.Column(rows, spacing=5, horizontal_alignment="center")

    def _build_weekly_summary(self):
        days = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        max_height = 80
        bars = []
        for d in days:
            h = random.randint(20, max_height)
            bars.append(ft.Column([
                ft.Container(width=30, height=h, bgcolor=self.theme["success"], border_radius=5),
                ft.Text(d, size=10, color=self.theme["text_secondary"]),
            ], horizontal_alignment="center", spacing=10))

        return ft.Row(bars, alignment="spaceAround", vertical_alignment="end")

    def _build_weather_widget(self):
        from services.weather_service import WeatherService
        weather = WeatherService.get_weather()
        recom   = WeatherService.get_recommendation(weather)

        return ft.Column([
            ft.Row([
                ft.Icon(ft.icons.CLOUDY_SNOWING, color=self.theme["info"]),
                ft.Text(weather, weight="bold", size=16),
            ], spacing=10),
            ft.Text(recom, size=12, color=self.theme["text_secondary"], italic=True),
        ], spacing=10)

    def _stat_line(self, icon, label, val, color):
        return ft.Row([
            ft.Icon(icon, color=color, size=20),
            ft.Text(label, size=14, color=self.theme["text_primary"], expand=True),
            ft.Text(val,   size=14, weight="bold", color=self.theme["text_primary"]),
        ], spacing=15)
