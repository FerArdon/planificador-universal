import flet as ft

class OnboardingTour(ft.Container):
    def __init__(self, page, theme, on_finish):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.on_finish = on_finish
        
        self.visible = False
        self.expand = True
        self.bgcolor = ft.Colors.with_opacity(0.85, "#000000")
        self.padding = 40
        self.alignment = ft.Alignment(0, 0)
        
        self.steps = [
            {
                "title": "Bienvenido a tu Planificador Pro",
                "desc": "Este es tu centro de control de vida y productividad. ¿Listo para subir de nivel?",
                "icon": ft.Icons.STARS
            },
            {
                "title": "Atajos de Teclado (Power User)",
                "desc": "Usa Ctrl+K para abrir la Paleta de Comandos. Ctrl+N para nueva tarea y Ctrl+D para el Dashboard.",
                "icon": ft.Icons.KEYBOARD
            },
            {
                "title": "Inteligencia AI Predictiva",
                "desc": "En la sección IA Predictiva, Gemini analiza tus finanzas y detecta patrones de burnout automáticamente.",
                "icon": ft.Icons.ANALYTICS
            },
            {
                "title": "Pomodoro con Enfoque",
                "desc": "Escribe exactamente en qué vas a trabajar y deja que el reloj cuide tu tiempo y energía.",
                "icon": ft.Icons.TIMER
            }
        ]
        self.current_step = 0
        self._build_step()

    def _build_step(self):
        step = self.steps[self.current_step]
        
        self.content = ft.Container(
            content=ft.Column([
                ft.Icon(step["icon"], size=80, color=self.theme["primary"]),
                ft.Text(step["title"], size=30, weight="bold", color=self.theme["text_primary"], text_align="center"),
                ft.Text(step["desc"], size=16, color=self.theme["text_secondary"], text_align="center"),
                ft.Container(height=30),
                ft.Row([
                    ft.TextButton(content=ft.Text("Omitir", color=self.theme["text_secondary"]), on_click=self._finish),
                    ft.Container(expand=True),
                    ft.ElevatedButton(
                        content=ft.Text(
                            "Siguiente" if self.current_step < len(self.steps)-1 else "¡Empezar ahora!",
                            color="black", weight="bold"),
                        bgcolor=self.theme["primary"],
                        on_click=self._next_step
                    )
                ], alignment="center")
            ], horizontal_alignment="center", spacing=20, tight=True),
            width=500,
            padding=40,
            bgcolor=self.theme["bg_dark"],
            border_radius=20,
            border=ft.Border.all(2, self.theme["primary"])
        )

    def _next_step(self, e):
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            self._build_step()
            self._pg.update()
        else:
            self._finish(None)

    def _finish(self, e):
        self.visible = False
        self.on_finish()
        self._pg.update()

    def start(self):
        self.visible = True
        self._pg.update()
