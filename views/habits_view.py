import flet as ft
from datetime import datetime, date
from database import Habito, HabitoLog, get_session

class HabitsView(ft.Container):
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
        # Header
        header = ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=self.on_back, icon_color=self.theme["primary"]),
            ft.Text("Rastreador de Hábitos", size=28, weight="bold", color=self.theme["text_primary"]),
            ft.Container(expand=True),
            ft.Button("Crear Hábito", icon=ft.icons.ADD, bgcolor=self.theme["primary"], color="black", on_click=self._show_add_habit_dialog),
        ])

        # Habit List
        self.habits_list = ft.Column(spacing=10)
        self.cargar_habitos()

        self.content = ft.Column([
            header,
            ft.Container(height=20),
            ft.Text("Métricas de Salud Diarias", size=20, weight="bold", color=self.theme["primary"]),
            self._build_health_metrics(),
            ft.Container(height=20),
            ft.Text("Lista de Hábitos", size=20, weight="bold", color=self.theme["primary"]),
            self.habits_list,
        ])

    def _build_health_metrics(self):
        from database import Bienestar
        hoy = date.today()
        registro = self.db.query(Bienestar).filter(Bienestar.user_id == self.user.id, Bienestar.fecha == hoy).first()
        
        self.vasos_val = registro.vasos_agua if registro else 0
        self.sueno_val = registro.horas_sueno if registro else 0.0

        self.vasos_txt = ft.Text(f"{self.vasos_val} / 8", size=16, weight="bold")
        self.sueno_txt = ft.Text(f"{self.sueno_val} hrs", size=16, weight="bold")

        return ft.Row([
            # Water Tracker
            ft.Container(
                content=ft.Column([
                    ft.Row([ft.Icon(ft.icons.WATER_DROP, color="blue"), ft.Text("Hidratación", weight="bold")]),
                    ft.Row([
                        ft.IconButton(ft.icons.REMOVE, on_click=lambda _: self._update_health("agua", -1), icon_size=18),
                        self.vasos_txt,
                        ft.IconButton(ft.icons.ADD, on_click=lambda _: self._update_health("agua", 1), icon_size=18),
                    ], alignment="center")
                ]),
                bgcolor=self.theme["bg_medium"], padding=15, border_radius=12, expand=True
            ),
            # Sleep Tracker
            ft.Container(
                content=ft.Column([
                    ft.Row([ft.Icon(ft.icons.BEDTIME, color="purple"), ft.Text("Sueño", weight="bold")]),
                    ft.Row([
                        ft.IconButton(ft.icons.REMOVE, on_click=lambda _: self._update_health("sueno", -0.5), icon_size=18),
                        self.sueno_txt,
                        ft.IconButton(ft.icons.ADD, on_click=lambda _: self._update_health("sueno", 0.5), icon_size=18),
                    ], alignment="center")
                ]),
                bgcolor=self.theme["bg_medium"], padding=15, border_radius=12, expand=True
            ),
        ], spacing=20)

    def _update_health(self, tipo, delta):
        from database import Bienestar
        hoy = date.today()
        registro = self.db.query(Bienestar).filter(Bienestar.user_id == self.user.id, Bienestar.fecha == hoy).first()
        
        if not registro:
            registro = Bienestar(user_id=self.user.id, fecha=hoy)
            self.db.add(registro)
        
        if tipo == "agua":
            registro.vasos_agua = max(0, (registro.vasos_agua or 0) + delta)
            self.vasos_txt.value = f"{registro.vasos_agua} / 8"
        elif tipo == "sueno":
            registro.horas_sueno = max(0, (registro.horas_sueno or 0.0) + delta)
            self.sueno_txt.value = f"{registro.horas_sueno} hrs"
            
        self.db.commit()
        self._pg.update()

    def cargar_habitos(self):
        self.habits_list.controls.clear()
        habitos = self.db.query(Habito).filter(Habito.user_id == self.user.id).all()
        
        hoy = date.today()
        
        if not habitos:
            self.habits_list.controls.append(ft.Text("Aún no tienes hábitos registrados.", italic=True, color=self.theme["text_secondary"]))
        else:
            for h in habitos:
                log = self.db.query(HabitoLog).filter(HabitoLog.habito_id == h.id, HabitoLog.fecha == hoy).first()
                completado = log is not None
                
                self.habits_list.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(h.icono or ft.icons.STAR, color=self.theme["primary"]),
                            ft.Column([
                                ft.Text(h.nombre, weight="bold", color=self.theme["text_primary"]),
                                ft.Text(h.categoria or "General", size=12, color=self.theme["text_secondary"]),
                            ], expand=True, spacing=2),
                            ft.Checkbox(value=completado, on_change=lambda e, hab=h: self._toggle_habit(hab, e.control.value))
                        ], spacing=15),
                        bgcolor=self.theme["bg_medium"],
                        padding=15,
                        border_radius=12
                    )
                )

    def _toggle_habit(self, habit, value):
        hoy = date.today()
        log = self.db.query(HabitoLog).filter(HabitoLog.habito_id == habit.id, HabitoLog.fecha == hoy).first()
        
        if value and not log:
            new_log = HabitoLog(habito_id=habit.id, fecha=hoy)
            self.db.add(new_log)
            # Add XP
            from services.gamification_service import GamificationService
            GamificationService.add_xp(self.user.id, 10)
        elif not value and log:
            self.db.delete(log)
        
        self.db.commit()
        self.cargar_habitos()
        self._pg.update()

    def _show_add_habit_dialog(self, e):
        nombre_field = ft.TextField(label="Nombre del Hábito")
        cat_dropdown = ft.Dropdown(
            label="Categoría",
            options=[
                ft.dropdown.Option("Salud"),
                ft.dropdown.Option("Productividad"),
                ft.dropdown.Option("Finanzas"),
                ft.dropdown.Option("Personal"),
            ],
            value="Salud"
        )
        
        def save_habit(ev):
            if nombre_field.value:
                new_h = Habito(
                    nombre=nombre_field.value,
                    categoria=cat_dropdown.value,
                    user_id=self.user.id
                )
                self.db.add(new_h)
                self.db.commit()
                self.cargar_habitos()
                self._pg.dialog.open = False
                self._pg.update()

        self._pg.dialog = ft.AlertDialog(
            title=ft.Text("Nuevo Hábito"),
            content=ft.Column([nombre_field, cat_dropdown], tight=True),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.Button("Crear", on_click=save_habit, bgcolor=self.theme["primary"], color="black")
            ]
        )
        self._pg.dialog.open = True
        self._pg.update()

    def _close_dialog(self):
        self._pg.dialog.open = False
        self._pg.update()
