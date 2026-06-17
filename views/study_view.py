import flet as ft
import time
import threading

class StudyView(ft.Column):
    def __init__(self, page, theme, on_navigate, on_back):
        super().__init__()
        self.main_page = page
        self.theme = theme
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.expand = True
        self.running = False
        self.seconds = 25 * 60
        
        self.timer_text = ft.Text("25:00", size=80, weight="bold", font_family="Playfair", color=self.theme.text_primary)
        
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
                    ft.Text("Sesiones de Estudio", font_family="Playfair", size=40, color=self.theme.text_primary, weight=ft.FontWeight.BOLD),
                ], spacing=10),
                ft.Icon(ft.icons.TIMER, color=self.theme.accent, size=30)
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        self.btn_start = ft.Button(
            "Comenzar Enfoque", 
            icon=ft.icons.PLAY_ARROW,
            on_click=self.toggle_timer,
            style=ft.ButtonStyle(color="white", bgcolor=self.theme.accent, padding=25)
        )

        content_card = ft.Container(
            content=ft.Column([
                ft.Text("Técnica Pomodoro", size=18, weight="bold", color=self.theme.text_secondary),
                ft.Container(
                    content=self.timer_text,
                    alignment=ft.Alignment(0, 0),
                    padding=40
                ),
                ft.Row([
                    self.btn_start,
                    ft.TextButton("Reiniciar", on_click=self.reset_timer)
                ], alignment="center", spacing=20),
                ft.Divider(height=40, color="transparent"),
                ft.Text("Historial de hoy: 3 sesiones completadas (75 min)", size=12, color=self.theme.text_secondary)
            ], horizontal_alignment="center"),
            bgcolor="#CCFFFFFF",
            border=ft.border.all(1, "#FFFFFF"),
            border_radius=20,
            padding=50,
            shadow=ft.BoxShadow(blur_radius=20, color="#0D000000", offset=ft.Offset(0, 5))
        )

        self.controls = [
            header,
            ft.Divider(height=20, color="transparent"),
            content_card
        ]

    def update_timer(self):
        while self.running and self.seconds > 0:
            time.sleep(1)
            self.seconds -= 1
            mins, secs = divmod(self.seconds, 60)
            self.timer_text.value = f"{mins:02d}:{secs:02d}"
            if self._pg: self.timer_text.update()
        
        if self.seconds == 0:
            self.running = False
            self.btn_start.text = "¡Terminado!"
            self.btn_start.icon = ft.icons.CHECK
            if self._pg: self.btn_start.update()

    def toggle_timer(self, e):
        if not self.running:
            self.running = True
            self.btn_start.text = "Pausar"
            self.btn_start.icon = ft.icons.PAUSE
            threading.Thread(target=self.update_timer, daemon=True).start()
        else:
            self.running = False
            self.btn_start.text = "Continuar"
            self.btn_start.icon = ft.icons.PLAY_ARROW
        self.btn_start.update()

    def reset_timer(self, e):
        self.running = False
        self.seconds = 25 * 60
        self.timer_text.value = "25:00"
        self.btn_start.text = "Comenzar Enfoque"
        self.btn_start.icon = ft.icons.PLAY_ARROW
        self.update()
