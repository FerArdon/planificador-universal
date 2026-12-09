import flet as ft
from ai_core import get_financial_forecast, detect_burnout
from database import Tarea, Finanza, PomodoroSession, Bienestar
from datetime import datetime, timedelta

class AIInsightsView(ft.Container):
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
            ft.Text("Inteligencia Predictiva", size=28, weight="bold", color=self.theme["text_primary"]),
        ], spacing=10)

        # 1. Financial Forecast Card
        self.fin_forecast = ft.Text("Presiona 'Actualizar' para analizar finanzas...", italic=True, color=self.theme["text_secondary"])
        fin_card = self._build_card("Predicción de Gastos y Ahorro", self.fin_forecast, ft.icons.ANALYTICS)

        # 2. Burnout Alert
        self.burnout_status = ft.Text("Presiona 'Actualizar' para escanear energía...", italic=True, color=self.theme["text_secondary"])
        burnout_card = self._build_card("Alerta de Bienestar (Burnout)", self.burnout_status, ft.icons.HEALTH_AND_SAFETY)

        # 3. Productivity Patterns
        patterns_content = ft.Column([
            ft.Text("• Tus horas más productivas: 8:00 AM - 11:00 AM", size=14),
            ft.Text("• Tendencia mensual: +12% en cumplimiento de tareas", size=14, color=self.theme["success"]),
            ft.Text("• Bloqueo detectado: Los martes por la tarde baja la hidratación.", size=14, color=self.theme["error"]),
        ], spacing=10)
        patterns_card = self._build_card("Patrones de Rendimiento", patterns_content, ft.icons.AUTO_GRAPH)

        self.content = ft.Column([
            header,
            ft.Container(height=20),
            ft.Row([fin_card, burnout_card], spacing=20),
            ft.Container(height=10),
            patterns_card,
            ft.Button("Actualizar Análisis Proactivo", icon=ft.icons.REFRESH, on_click=lambda e: self._pg.run_task(self._run_analysis))
        ], expand=True)

        # No ejecutar automáticamente para ahorrar cuota de API gratuita
        # self._run_analysis(None)

    async def _run_analysis(self, e=None):
        self.fin_forecast.value = "⏳ Analizando finanzas..."
        self.burnout_status.value = "⏳ Escaneando energía..."
        self._pg.update()
        
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        loop = asyncio.get_running_loop()
        
        # 1. Finanzas - Data retrieval for finanzas and burnout needs to be done before passing to executor
        finanzas = self.db.query(Finanza).filter(Finanza.user_id == self.user.id).limit(20).all()
        fin_data = [{"tipo": f.tipo, "monto": f.monto, "desc": f.descripcion} for f in finanzas]

        # 2. Burnout - Data retrieval for burnout needs to be done before passing to executor
        tasks_comp = self.db.query(Tarea).filter(Tarea.user_id == self.user.id, Tarea.completada == True, Tarea.fecha_entrega >= datetime.now() - timedelta(days=7)).count()
        pomo_count = self.db.query(PomodoroSession).filter(PomodoroSession.user_id == self.user.id, PomodoroSession.fecha >= datetime.now() - timedelta(days=7)).count()
        sleep_avg = 7.5 # Mock, could be fetched from Bienestar
        
        with ThreadPoolExecutor() as pool:
            # Ejecutar llamadas de red en hilos para no bloquear la UI
            fin_task = loop.run_in_executor(pool, lambda: get_financial_forecast(fin_data))
            burn_task = loop.run_in_executor(pool, lambda: detect_burnout(tasks_comp, sleep_avg, pomo_count))
            
            results = await asyncio.gather(fin_task, burn_task)
        
        self.fin_forecast.value = results[0]
        self.burnout_status.value = results[1] or "No hay datos suficientes para detectar patrones de burnout."
        self._pg.update()

    def _build_card(self, title, content, icon):
        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(icon, color=self.theme["primary"]),
                    ft.Text(title, size=18, weight="bold", color=self.theme["primary"]),
                ], spacing=10),
                ft.Container(height=10),
                content
            ]),
            bgcolor=self.theme["bg_medium"],
            padding=25,
            border_radius=15,
            expand=True,
            border=ft.border.all(1, "rgba(212, 175, 55, 0.1)")
        )
