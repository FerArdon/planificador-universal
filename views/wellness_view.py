import flet as ft
from database import RuedaVida
import datetime

class WellnessView(ft.Column):
    def __init__(self, page, theme, on_navigate, on_back, db, sub_view="wheel"):
        super().__init__()
        self.main_page = page
        self.theme = theme
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.db = db
        self.sub_view = sub_view
        self.expand = True
        self.scroll = ft.ScrollMode.AUTO
        
        self._load_data()
        self._build_ui()

    def _load_data(self):
        if self.sub_view == "wheel":
            self.wheel_data = self.db.query(RuedaVida).order_by(RuedaVida.fecha.desc()).first()
            if not self.wheel_data:
                self.wheel_data = RuedaVida()
                self.db.add(self.wheel_data)
                self.db.commit()

    def _build_ui(self):
        title = "Rueda de la Vida" if self.sub_view == "wheel" else "Reto de 21 Días"
        
        header = ft.Row([
            ft.Row([
                ft.IconButton(ft.icons.ARROW_BACK_IOS_NEW_ROUNDED, icon_color=self.theme.accent, on_click=self.on_back),
                ft.Text(title, font_family="Playfair", size=32, weight="bold", color=self.theme.text_primary),
            ], spacing=10),
            ft.Icon(ft.icons.AUTO_GRAPH_ROUNDED if self.sub_view == "wheel" else ft.icons.FLAMING_CHILI, color=self.theme.accent, size=30)
        ], alignment="spaceBetween")

        content = ft.Column(spacing=20)
        if self.sub_view == "wheel":
            content.controls.append(self._build_wheel_logic())
        else:
            content.controls.append(self._build_challenge_placeholder())

        self.controls = [header, ft.Divider(height=20, color="transparent"), content]

    def _build_wheel_logic(self):
        # 8 Categories
        cats = [
            ("Salud", "salud"), ("Dinero", "dinero"), ("Amor", "amor"), 
            ("Trabajo", "trabajo"), ("Ocio", "ocio"), ("Crecimiento", "crecimiento"),
            ("Familia", "familia"), ("Entorno", "entorno")
        ]
        
        sliders = []
        for label, attr in cats:
            val = getattr(self.wheel_data, attr)
            def on_change(e, a=attr):
                setattr(self.wheel_data, a, int(e.control.value))
                self.db.commit()
                self.main_page.show_message(f"Actualizado: {a}")

            sliders.append(
                ft.Row([
                    ft.Text(label, width=100, weight="w500"),
                    ft.Slider(min=1, max=10, divisions=9, value=val, label="{value}", expand=True, on_change=on_change)
                ])
            )

        return ft.Container(
            content=ft.Column([
                ft.Text("Evalúa tu equilibrio de vida", size=16, color=self.theme.text_secondary),
                ft.Column(sliders, spacing=5),
                ft.Button("Finalizar Evaluación", on_click=lambda _: self.on_back(None), bgcolor=self.theme.accent, color="white")
            ], spacing=15),
            padding=25, bgcolor="white", border_radius=20, border=ft.border.all(1, "rgba(0,0,0,0.05)")
        )

    def _build_challenge_placeholder(self):
        return ft.Text("Sección de Reto de 21 Días - Próximamente", italic=True)
