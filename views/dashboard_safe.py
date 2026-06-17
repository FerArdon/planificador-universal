import flet as ft
import datetime
import calendar

class Dashboard(ft.Container):
    def __init__(self, theme, db):
        super().__init__()
        self.theme = theme
        self.db = db
        self.expand = True
        self.padding = 20
        self.bgcolor = theme.bg_main
        self._build_ui()

    def _build_ui(self):
        # Extremely simplified UI to ensure rendering
        self.content = ft.Column([
            ft.Text("Dashboard de Vida", size=32, weight="bold", color=self.theme.text_primary),
            ft.Text(datetime.date.today().strftime("%A, %d de %B"), size=16, color=self.theme.text_secondary),
            ft.Divider(height=20),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("Agua", weight="bold"),
                        ft.Text("8 vasos meta", size=12)
                    ]),
                    bgcolor="white", padding=20, border_radius=15, expand=1
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Sueño", weight="bold"),
                        ft.Text("8 horas meta", size=12)
                    ]),
                    bgcolor="white", padding=20, border_radius=15, expand=1
                )
            ], spacing=20)
        ], scroll=ft.ScrollMode.AUTO)
