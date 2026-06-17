import flet as ft
import datetime

class KeyDatesView(ft.Column):
    def __init__(self, page, theme, on_navigate, on_back):
        super().__init__()
        self.main_page = page
        self.theme = theme
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.expand = True
        self.scroll = ft.ScrollMode.AUTO

        # Mock Data
        self.dates = [
            {"title": "Aniversario", "date": "15 Mayo", "type": "Clave"},
            {"title": "Cumpleaños Mamá", "date": "22 Junio", "type": "Cumpleaños"},
            {"title": "Renovación Seguro", "date": "10 Septiembre", "type": "Clave"},
            {"title": "Cumpleaños Fer", "date": "12 Diciembre", "type": "Cumpleaños"},
        ]

        header = ft.Row(
            controls=[
                ft.Row([
                    ft.IconButton(
                        ft.icons.ARROW_BACK_IOS_NEW_ROUNDED, 
                        icon_color=self.theme.accent, 
                        tooltip="Regresar",
                        on_click=self.on_back
                    ),
                    ft.Text("Fechas y Cumpleaños", font_family="Playfair", size=40, color=self.theme.text_primary, weight=ft.FontWeight.BOLD),
                ], spacing=10),
                ft.Icon(ft.icons.EVENT_AVAILABLE, color=self.theme.accent, size=30)
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        self.list_view = ft.Column(spacing=10)
        self._render_items()

        content_card = ft.Container(
            content=ft.Column([
                self.list_view,
                ft.Container(
                    content=ft.Text("+ Agregar fecha", color=self.theme.accent),
                    padding=ft.padding.only(top=20),
                    on_click=lambda _: print("Add date")
                )
            ]),
            bgcolor="#CCFFFFFF",
            border=ft.border.all(1, "#FFFFFF"),
            border_radius=20,
            padding=30,
            shadow=ft.BoxShadow(blur_radius=20, color="#0D000000", offset=ft.Offset(0, 5))
        )

        self.controls = [
            header,
            ft.Divider(height=20, color="transparent"),
            content_card
        ]

    def _render_items(self):
        self.list_view.controls.clear()
        for item in self.dates:
            icon = ft.icons.CAKE if item["type"] == "Cumpleaños" else ft.icons.STAR
            self.list_view.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Row([
                            ft.Icon(icon, color=self.theme.accent, size=20),
                            ft.Column([
                                ft.Text(item["title"], weight="bold", color=self.theme.text_primary),
                                ft.Text(item["type"], size=12, color=self.theme.text_secondary),
                            ], spacing=0)
                        ], spacing=15),
                        ft.Text(item["date"], weight="bold", color=self.theme.text_primary)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="white",
                    padding=15,
                    border_radius=12,
                    border=ft.border.all(1, "rgba(0,0,0,0.05)")
                )
            )
