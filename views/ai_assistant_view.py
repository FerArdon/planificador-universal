import flet as ft
from ai_core import ask_assistant
from database import Tarea, Finanza, HabitoLog, get_session
from datetime import datetime
from utils.snack import show_snack
from utils.currency import CURRENCIES, get_currency, format_money

class AIAssistantView(ft.Container):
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
        
        self.chat_history = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=15)
        self.input_field = ft.TextField(
            hint_text="Pregúntame lo que quieras...",
            expand=True,
            border_radius=25,
            bgcolor=theme["bg_medium"],
            border_color=theme["primary"],
            on_submit=self._send_message
        )
        
        self._init_ui()

    def _init_ui(self):
        # Header
        header = ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=self.on_back, icon_color=self.theme["primary"]),
            ft.Row([
                ft.Icon(ft.icons.STARS, color=self.theme["primary"]),
                ft.Text("Asistente Gemini AI", size=24, weight="bold", color=self.theme["text_primary"]),
            ], spacing=10),
        ])

        # Chat Area
        chat_container = ft.Container(
            content=self.chat_history,
            expand=True,
            padding=20,
            bgcolor="rgba(0,0,0,0.1)",
            border_radius=15,
        )

        # Voice command button (Mock)
        voice_btn = ft.IconButton(
            ft.icons.MIC,
            icon_color=self.theme["primary"],
            on_click=self._start_voice_simulation,
            tooltip="Comando de voz"
        )

        input_row = ft.Row([
            voice_btn,
            self.input_field,
            ft.IconButton(ft.icons.SEND_ROUNDED, icon_color=self.theme["primary"], on_click=self._send_message)
        ], spacing=10)

        self.content = ft.Column([
            header,
            ft.Container(height=10),
            ft.Text("Coach de vida, analista financiero y asistente personal.", color=self.theme["text_secondary"], italic=True),
            ft.Container(height=10),
            chat_container,
            ft.Container(height=20),
            input_row
        ], expand=True)

        # Welcome message
        self._add_bubble("¡Hola FER! Soy Gemini, tu asistente personal. ¿En qué puedo ayudarte hoy? Puedo analizar tus gastos, tus hábitos o darte un consejo motivacional.", is_ai=True)

    async def _send_message(self, e):
        user_text = self.input_field.value.strip()
        if not user_text: return
        
        self._add_bubble(user_text, is_ai=False)
        self.input_field.value = ""
        self._pg.update()
        
        # Indicador de carga
        thinking_bubble = ft.Container(
            content=ft.Row([
                ft.ProgressRing(width=16, height=16, stroke_width=2),
                ft.Text("Gemini está pensando...", italic=True, size=12, color=self.theme["text_secondary"])
            ], spacing=10),
            padding=10,
            alignment=ft.Alignment(-1, 0)
        )
        self.chat_history.controls.append(thinking_bubble)
        self._pg.update()
        
        # Get Context Data (Hacemos esto rápido fuera del pensamiento si es posible)
        context = self._gather_context()
        
        # Call AI en un hilo separado para no bloquear
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        
        loop = asyncio.get_running_loop()
        with ThreadPoolExecutor() as pool:
            response = await loop.run_in_executor(pool, lambda: ask_assistant(user_text, context))
        
        # Remover indicador y añadir respuesta
        self.chat_history.controls.remove(thinking_bubble)
        self._add_bubble(response, is_ai=True)
        self._pg.update()

    def _gather_context(self):
        # Fetch summary of current state to pass to LLM
        tasks = self.db.query(Tarea).filter(Tarea.user_id == self.user.id, Tarea.completada == False).limit(5).all()
        finances = self.db.query(Finanza).filter(Finanza.user_id == self.user.id).limit(5).all()
        
        ctx = f"Usuario: {self.user.full_name}\n"
        ctx += f"Tareas pendientes principales: {', '.join([t.titulo for t in tasks])}\n"
        ctx += f"Últimas transacciones: {', '.join([f'{f.tipo}: {format_money(f.monto, self.user)}' for f in finances])}\n"
        ctx += f"Moneda del usuario: {CURRENCIES[get_currency(self.user)][1]} (usa siempre esa moneda al hablar de dinero)\n"
        ctx += f"Fecha actual: {datetime.now().strftime('%d/%m/%Y')}\n"
        return ctx

    def _add_bubble(self, text, is_ai=True):
        bubble = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.icons.STARS if is_ai else ft.icons.PERSON, size=15, color=self.theme["primary"] if is_ai else self.theme["info"]),
                    ft.Text("GEMINI" if is_ai else "TÚ", size=10, weight="bold", color=self.theme["text_secondary"]),
                ], spacing=5),
                ft.Markdown(text, selectable=True)
            ], spacing=5),
            padding=15,
            bgcolor=self.theme["bg_medium"] if is_ai else "rgba(212, 175, 55, 0.1)",
            border_radius=ft.border_radius.only(
                top_left=15, top_right=15, 
                bottom_right=15 if is_ai else 0,
                bottom_left=0 if is_ai else 15
            ),
            width=self._pg.width * 0.6 if self._pg.width else 400,
            alignment=ft.Alignment(-1, 0) if is_ai else ft.Alignment(1, 0)
        )
        self.chat_history.controls.append(
            ft.Row([bubble], alignment="start" if is_ai else "end")
        )
        try:
            if self.chat_history.page:
                # scroll_to es async: sin loop corriendo (p.ej. burbuja de bienvenida
                # en __init__) no hay dónde agendarla, así que se descarta sin más.
                coro = self.chat_history.scroll_to(offset=-1, duration=300)
                import asyncio
                try:
                    asyncio.get_running_loop().create_task(coro)
                except RuntimeError:
                    coro.close()
        except RuntimeError:
            pass  # el control aún no se agregó a la página

    def _start_voice_simulation(self, e):
        self.input_field.value = "Claude, agrega tarea: Estudiar Geometría" # En honor a tu perfil técnico
        show_snack(self._pg, ft.SnackBar(content=ft.Text("🎙️ Escuchando... (Simulado)")))
        self._pg.update()
        import asyncio
        async def delay_send():
            await asyncio.sleep(1.5)
            await self._send_message(None)
        self._pg.run_task(delay_send)
