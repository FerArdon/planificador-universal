import asyncio
from collections import Counter
from datetime import datetime, timedelta, date

import flet as ft
from ai_core import get_financial_forecast, detect_burnout
from utils.currency import get_currency
from database import Tarea, Finanza, PomodoroSession, Bienestar

_DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábados", "domingos"]
_TIMEOUT_IA = 90  # segundos máximos esperando a la IA antes de mostrar error


class AIInsightsView(ft.Container):
    def __init__(self, page, theme, user, on_navigate, on_back, db):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.user = user
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.db = db
        self._running = False

        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30

        self._init_ui()

    def _init_ui(self):
        header = ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=self.on_back, icon_color=self.theme["primary"]),
            ft.Text("Inteligencia Predictiva", size=28, weight="bold", color=self.theme["text_primary"]),
        ], spacing=10)

        # 1. Predicción financiera (IA)
        self.fin_forecast = ft.Text("Presiona 'Actualizar' para analizar finanzas...", italic=True,
                                    color=self.theme["text_secondary"], selectable=True)
        fin_card = self._build_card("Predicción de Gastos y Ahorro", self.fin_forecast, ft.icons.ANALYTICS)

        # 2. Alerta de burnout (IA)
        self.burnout_status = ft.Text("Presiona 'Actualizar' para escanear energía...", italic=True,
                                      color=self.theme["text_secondary"], selectable=True)
        burnout_card = self._build_card("Alerta de Bienestar (Burnout)", self.burnout_status, ft.icons.HEALTH_AND_SAFETY)

        # 3. Patrones de rendimiento (calculados localmente con tus datos, sin IA)
        self.patterns_content = ft.Column(spacing=10)
        patterns_card = self._build_card("Patrones de Rendimiento", self.patterns_content, ft.icons.AUTO_GRAPH)
        self._refresh_patterns()

        self.refresh_btn = ft.Button("Actualizar Análisis Proactivo", icon=ft.icons.REFRESH,
                                     on_click=self._on_refresh_click)
        self.last_update = ft.Text("", size=12, color=self.theme["text_secondary"])

        self.content = ft.Column([
            header,
            ft.Container(height=20),
            ft.Row([fin_card, burnout_card], spacing=20, vertical_alignment=ft.CrossAxisAlignment.START),
            ft.Container(height=10),
            patterns_card,
            ft.Row([self.refresh_btn, self.last_update], spacing=15),
        ], expand=True, scroll=ft.ScrollMode.AUTO)

        # No se ejecuta automáticamente para ahorrar cuota de API gratuita

    # ── Acciones ──────────────────────────────────────────────────────────
    def _on_refresh_click(self, e):
        if self._running:
            return
        self._pg.run_task(self._run_analysis)

    def _set_text(self, ctrl, value, color=None, italic=False):
        ctrl.value = value
        ctrl.italic = italic
        ctrl.color = color or self.theme["text_primary"]

    async def _run_analysis(self, e=None):
        self._running = True
        self.refresh_btn.disabled = True
        self._set_text(self.fin_forecast, "⏳ Analizando finanzas...", self.theme["text_secondary"], True)
        self._set_text(self.burnout_status, "⏳ Escaneando energía...", self.theme["text_secondary"], True)
        self._safe_update()

        try:
            self._refresh_patterns()
            fin_data, tasks_comp, sleep_avg, pomo_count = self._collect_data()

            fin_task = asyncio.to_thread(get_financial_forecast, fin_data, get_currency(self.user))
            burn_task = asyncio.to_thread(detect_burnout, tasks_comp, sleep_avg, pomo_count)
            results = await asyncio.wait_for(
                asyncio.gather(fin_task, burn_task, return_exceptions=True), timeout=_TIMEOUT_IA)

            for ctrl, res in zip((self.fin_forecast, self.burnout_status), results):
                if isinstance(res, Exception):
                    self._set_text(ctrl, f"⚠️ Error inesperado: {res}", self.theme["error"])
                elif not res:
                    self._set_text(ctrl, "No hay datos suficientes para el análisis.", self.theme["text_secondary"], True)
                elif str(res).startswith("⚠️"):
                    self._set_text(ctrl, res, self.theme["warning"])
                else:
                    self._set_text(ctrl, res)
            self.last_update.value = f"Última actualización: {datetime.now().strftime('%I:%M %p')}"
        except asyncio.TimeoutError:
            msg = f"⚠️ La IA no respondió en {_TIMEOUT_IA} segundos. Revisa tu internet e intenta de nuevo."
            self._set_text(self.fin_forecast, msg, self.theme["warning"])
            self._set_text(self.burnout_status, msg, self.theme["warning"])
        except Exception as ex:
            print(f"[AIInsights] Error en análisis: {ex}")
            msg = f"⚠️ No se pudo completar el análisis: {ex}"
            self._set_text(self.fin_forecast, msg, self.theme["error"])
            self._set_text(self.burnout_status, msg, self.theme["error"])
        finally:
            self._running = False
            self.refresh_btn.disabled = False
            self._safe_update()

    def _safe_update(self):
        try:
            self._pg.update()
        except Exception as ex:
            print(f"[AIInsights] No se pudo refrescar la vista: {ex}")

    # ── Datos ─────────────────────────────────────────────────────────────
    def _collect_data(self):
        uid = self.user.id
        hace_7 = datetime.now() - timedelta(days=7)
        finanzas = (self.db.query(Finanza).filter(Finanza.user_id == uid)
                    .order_by(Finanza.fecha.desc()).limit(30).all())
        fin_data = [{"tipo": f.tipo, "monto": f.monto, "categoria": f.categoria, "desc": f.descripcion}
                    for f in finanzas]
        tasks_comp = self.db.query(Tarea).filter(
            Tarea.user_id == uid, Tarea.completada == True, Tarea.fecha_entrega >= hace_7).count()
        pomo_count = self.db.query(PomodoroSession).filter(
            PomodoroSession.user_id == uid, PomodoroSession.fecha >= datetime.utcnow() - timedelta(days=7)).count()
        suenos = [b.horas_sueno for b in self.db.query(Bienestar).filter(
            Bienestar.user_id == uid, Bienestar.fecha >= date.today() - timedelta(days=7)).all()
            if b.horas_sueno]
        sleep_avg = sum(suenos) / len(suenos) if suenos else None
        return fin_data, tasks_comp, sleep_avg, pomo_count

    def _refresh_patterns(self):
        lines = []
        try:
            uid = self.user.id
            # Horas más productivas (sesiones Pomodoro, guardadas en UTC → hora local)
            offset = datetime.now() - datetime.utcnow()
            sesiones = self.db.query(PomodoroSession).filter(PomodoroSession.user_id == uid).all()
            horas = Counter((s.fecha + offset).hour for s in sesiones if s.fecha)
            if horas:
                h, n = horas.most_common(1)[0]
                ini = datetime(2000, 1, 1, h).strftime("%I:%M %p")
                fin = datetime(2000, 1, 1, (h + 1) % 24).strftime("%I:%M %p")
                lines.append((f"• Tu hora más productiva: {ini} - {fin} ({n} pomodoros)", None))
            else:
                lines.append(("• Completa sesiones Pomodoro para detectar tus horas más productivas.", "text_secondary"))

            # Tendencia: tareas completadas últimos 30 días vs. 30 anteriores
            hoy = datetime.now()
            def completadas(desde, hasta):
                return self.db.query(Tarea).filter(
                    Tarea.user_id == uid, Tarea.completada == True,
                    Tarea.fecha_entrega >= desde, Tarea.fecha_entrega < hasta).count()
            act = completadas(hoy - timedelta(days=30), hoy + timedelta(days=1))
            ant = completadas(hoy - timedelta(days=60), hoy - timedelta(days=30))
            if ant:
                pct = (act - ant) / ant * 100
                color = "success" if pct >= 0 else "error"
                lines.append((f"• Tendencia mensual: {pct:+.0f}% en tareas completadas ({act} vs {ant})", color))
            elif act:
                lines.append((f"• Este mes completaste {act} tareas.", "success"))
            else:
                lines.append(("• Aún no hay tareas completadas para calcular tendencia.", "text_secondary"))

            # Día con menor hidratación
            reg = self.db.query(Bienestar).filter(Bienestar.user_id == uid,
                                                  Bienestar.fecha >= date.today() - timedelta(days=60)).all()
            por_dia = {}
            for b in reg:
                if b.fecha:
                    por_dia.setdefault(b.fecha.weekday(), []).append(b.vasos_agua or 0)
            if len(por_dia) >= 3:
                dia, vals = min(por_dia.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
                prom = sum(vals) / len(vals)
                lines.append((f"• Punto débil: los {_DIAS[dia]} tomas menos agua ({prom:.1f} vasos en promedio).", "error"))
            else:
                lines.append(("• Registra agua y sueño en Hábitos para detectar bloqueos.", "text_secondary"))
        except Exception as ex:
            print(f"[AIInsights] Error calculando patrones: {ex}")
            lines = [(f"⚠️ No se pudieron calcular los patrones: {ex}", "error")]

        self.patterns_content.controls = [
            ft.Text(t, size=14, color=self.theme[c] if c else self.theme["text_primary"]) for t, c in lines]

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
