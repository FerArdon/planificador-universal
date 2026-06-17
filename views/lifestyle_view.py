import flet as ft

class LifestyleView(ft.Column):
    def __init__(self, page, theme, on_navigate, on_back, sub_view="travel"):
        super().__init__()
        self.main_page = page
        self.theme = theme
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.sub_view = sub_view
        self.expand = True
        self.scroll = ft.ScrollMode.AUTO

        self._build_ui()

    def _build_ui(self):
        title = "Planificador de Viajes" if self.sub_view == "travel" else "Gestor de Contraseñas"
        icon_name = ft.icons.FLIGHT_TAKEOFF if self.sub_view == "travel" else ft.icons.PASSWORD_ROUNDED

        header = ft.Row(
            controls=[
                ft.Row([
                    ft.IconButton(
                        ft.icons.ARROW_BACK_IOS_NEW_ROUNDED, 
                        icon_color=self.theme.accent, 
                        tooltip="Regresar",
                        on_click=self.on_back
                    ),
                    ft.Text(title, font_family="Playfair", size=40, color=self.theme.text_primary, weight=ft.FontWeight.BOLD),
                ], spacing=10),
                ft.Icon(icon_name, color=self.theme.accent, size=30)
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        content = ft.Column(spacing=20)
        
        if self.sub_view == "travel":
            content.controls.append(self._build_travel_planner())
        else:
            content.controls.append(self._build_password_manager())

        content_card = ft.Container(
            content=content,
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

    def _build_travel_planner(self):
        trips = [
            {"dest": "Roatán, Honduras", "date": "15-20 Julio", "status": "Planeado"},
            {"dest": "Antigua, Guatemala", "date": "10-15 Octubre", "status": "En mente"},
        ]
        
        trip_list = ft.Column(spacing=10)
        for trip in trips:
            trip_list.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(trip["dest"], weight="bold", size=16),
                            ft.Text(trip["date"], size=13, color=self.theme.text_secondary),
                        ], spacing=2),
                        ft.Container(
                            content=ft.Text(trip["status"], size=10, color="white", weight="bold"),
                            bgcolor=self.theme.accent,
                            padding=ft.padding.symmetric(horizontal=10, vertical=3),
                            border_radius=10
                        )
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="white",
                    padding=15,
                    border_radius=12,
                    border=ft.border.all(1, "rgba(0,0,0,0.05)")
                )
            )
        return ft.Column([
            ft.Text("Próximas Aventuras", weight="bold", size=18, color=self.theme.text_secondary),
            trip_list,
            ft.TextButton("+ Añadir destino", icon=ft.icons.ADD)
        ])

    def _build_password_manager(self):
        items = [
            {"service": "Google", "user": "fer.ardon@gmail.com"},
            {"service": "GitHub", "user": "fer_dev"},
            {"service": "Flet Cloud", "user": "fardon"},
        ]
        
        pass_list = ft.Column(spacing=10)
        for item in items:
            pass_list.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Row([
                            ft.Icon(ft.icons.KEY_ROUNDED, color=self.theme.accent, size=18),
                            ft.Column([
                                ft.Text(item["service"], weight="bold"),
                                ft.Text(item["user"], size=12, color=self.theme.text_secondary),
                            ], spacing=0)
                        ], spacing=15),
                        ft.IconButton(ft.icons.VISIBILITY_OUTLINED, icon_size=18, icon_color=self.theme.text_secondary)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="white",
                    padding=15,
                    border_radius=12,
                    border=ft.border.all(1, "rgba(0,0,0,0.05)")
                )
            )
        return ft.Column([
            ft.Container(
                content=ft.Row([
                    ft.Icon(ft.icons.LOCK, color=self.theme.accent, size=16),
                    ft.Text("Almacenamiento Local Seguro", size=12, color=self.theme.text_secondary)
                ]),
                padding=10
            ),
            pass_list,
            ft.TextButton("+ Nuevo registro", icon=ft.icons.ADD)
        ])
