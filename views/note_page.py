import flet as ft

class NotePage(ft.Column):
    def __init__(self, page, theme, on_navigate, on_back, style="lines"):
        super().__init__()
        self.main_page = page
        self.theme = theme
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.style = style # lines, grid, dots, blank
        self.expand = True
        
        # Header
        header = ft.Row(
            controls=[
                ft.Row([
                    ft.IconButton(
                        ft.icons.ARROW_BACK_IOS_NEW_ROUNDED, 
                        icon_color=self.theme.accent, 
                        tooltip="Regresar",
                        on_click=self.on_back
                    ),
                    ft.Text(f"Nota: Estilo {self.style.capitalize()}", font_family="Playfair", size=32, color=self.theme.text_primary, weight=ft.FontWeight.BOLD),
                ], spacing=10),
                ft.IconButton(ft.icons.CLOSE, on_click=lambda _: self.on_close())
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        # Paper background
        paper = ft.Container(
            content=ft.TextField(
                multiline=True,
                min_lines=30,
                border=ft.InputBorder.NONE,
                cursor_color=self.theme.accent,
                text_style=ft.TextStyle(size=14, color=self.theme.text_primary),
                # Paper background texture simulation
                bgcolor="white",
            ),
            expand=True,
            padding=40,
            border_radius=10,
            border=ft.border.all(1, "rgba(0,0,0,0.1)"),
            shadow=ft.BoxShadow(blur_radius=10, color="rgba(0,0,0,0.05)")
        )

        self.controls = [
            header,
            ft.Divider(height=20, color="transparent"),
            paper
        ]

    def on_close(self):
         self.on_back()
