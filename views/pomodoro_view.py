import flet as ft
import asyncio
from datetime import datetime
from database import PomodoroSession, Tarea
from utils.snack import show_snack

# ── Duraciones configurables (segundos) ─────────────────────────────────────
FOCUS_SECS               = 25 * 60
SHORT_BREAK_SECS         = 5  * 60
LONG_BREAK_SECS          = 15 * 60
CYCLES_BEFORE_LONG_BREAK = 4

# ── Metadatos de cada estado ──────────────────────────────────────────────────
STATES = {
    "focus":       {"label": "🍅 Concentración",  "color": "#4CAF50"},  # verde
    "short_break": {"label": "☕ Descanso Corto",  "color": "#2196F3"},  # azul
    "long_break":  {"label": "🌿 Descanso Largo",  "color": "#9C27B0"},  # morado
}


class PomodoroView(ft.Container):
    def __init__(self, page, theme, user, on_navigate, on_back, db):
        super().__init__()

        # ── 1. ESTADO INTERNO primero — antes de cualquier propiedad Flet ──────
        # Flet puede llamar internamente a _notify() al asignar propiedades;
        # el estado debe existir para que cualquier callback no falle.
        self.mode            = "focus"
        self.seconds         = FOCUS_SECS
        self.is_running      = False
        self.timer_task      = None   # referencia al asyncio Task activo
        self.total_pomodoros = 0
        self.cycle_count     = 0      # sesiones focus completadas dentro del bloque

        # ── 2. Referencias externas ───────────────────────────────────────────
        self._pg         = page   # FIX Flet 0.84: 'page' es propiedad reservada
        self._thm        = theme  # FIX Flet 0.84: 'theme' es propiedad reservada
        self.user        = user
        self.on_navigate = on_navigate
        self.on_back     = on_back
        self.db          = db

        # ── 3. Propiedades visuales del Container ─────────────────────────────
        self.expand  = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30

        self._init_ui()

    # ─────────────────────────────────────────────────────────────────────────
    # UI
    # ─────────────────────────────────────────────────────────────────────────

    def _init_ui(self):
        info = STATES[self.mode]

        # Etiqueta de modo
        self.mode_label = ft.Text(
            info["label"], size=20, weight="bold", color=info["color"]
        )

        # Número grande del timer
        self.timer_text = ft.Text(
            "25:00", size=80, weight="bold", color=info["color"]
        )

        # Anillo de progreso
        self.progress_ring = ft.ProgressRing(
            value=1.0, stroke_width=10, width=250, height=250,
            color=info["color"], bgcolor=self._thm["bg_medium"]
        )

        # Contador de ciclos y pomodoros
        self.cycle_label = ft.Text(
            self._cycle_text(), size=14, color=self._thm["text_secondary"]
        )

        # Botones de control
        controls_row = ft.Row([
            ft.IconButton(
                ft.icons.PLAY_ARROW_ROUNDED, icon_size=44,
                on_click=self._start_timer,
                icon_color=self._thm["success"],
                tooltip="Iniciar"
            ),
            ft.IconButton(
                ft.icons.PAUSE_ROUNDED, icon_size=44,
                on_click=self._pause_timer,
                icon_color=self._thm["info"],
                tooltip="Pausar"
            ),
            ft.IconButton(
                ft.icons.REPLAY_ROUNDED, icon_size=44,
                on_click=self._reset_timer,
                icon_color=self._thm["error"],
                tooltip="Reiniciar fase"
            ),
            ft.IconButton(
                ft.icons.SKIP_NEXT_ROUNDED, icon_size=44,
                on_click=self._skip_phase,
                icon_color=self._thm["text_secondary"],
                tooltip="Saltar a siguiente fase"
            ),
        ], alignment="center", spacing=20)

        # Duraciones configurables (solo editables mientras el timer está detenido)
        self.focus_min_input = ft.TextField(
            label="Enfoque (min)", value=str(FOCUS_SECS // 60), width=110,
            keyboard_type=ft.KeyboardType.NUMBER, on_change=self._on_duration_change,
        )
        self.short_break_min_input = ft.TextField(
            label="Descanso corto (min)", value=str(SHORT_BREAK_SECS // 60), width=140,
            keyboard_type=ft.KeyboardType.NUMBER, on_change=self._on_duration_change,
        )
        self.long_break_min_input = ft.TextField(
            label="Descanso largo (min)", value=str(LONG_BREAK_SECS // 60), width=140,
            keyboard_type=ft.KeyboardType.NUMBER, on_change=self._on_duration_change,
        )
        duraciones_row = ft.Row(
            [self.focus_min_input, self.short_break_min_input, self.long_break_min_input],
            alignment="center", spacing=15,
        )

        # Campo de actividad
        self.activity_input = ft.TextField(
            hint_text="¿En qué vas a enfocarte? (Ej: Estudiar, Reporte...)",
            border_color=self._thm["accent"],
            width=350,
            text_align=ft.TextAlign.CENTER,
            border_radius=12,
            bgcolor=self._thm["bg_medium"],
            color=self._thm["text_primary"],
        )

        # Selector de tarea existente
        self.task_selector = ft.PopupMenuButton(
            icon=ft.icons.LIST_ALT_ROUNDED,
            items=[],
            tooltip="Vincular con una tarea existente"
        )
        self._load_tareas()

        self.content = ft.Column([
            ft.Row([
                ft.IconButton(
                    ft.icons.ARROW_BACK,
                    on_click=self.on_back,
                    icon_color=self._thm["primary"]
                ),
                ft.Text("Pomodoro Pro", size=28, weight="bold",
                        color=self._thm["text_primary"]),
            ]),
            ft.Container(height=20),
            self.mode_label,
            ft.Container(height=20),
            ft.Stack([
                ft.Container(
                    content=self.progress_ring,
                    alignment=ft.Alignment(0, 0)  # FIX Flet 0.84: ft.alignment.center eliminado
                ),
                ft.Container(
                    content=self.timer_text,
                    alignment=ft.Alignment(0, 0)  # FIX Flet 0.84: ft.alignment.center eliminado
                ),
            ], height=250),
            ft.Container(height=30),
            controls_row,
            ft.Container(height=15),
            self.cycle_label,
            ft.Container(height=20),
            duraciones_row,
            ft.Container(height=20),
            ft.Column([
                ft.Row([
                    self.activity_input,
                    self.task_selector,
                ], alignment="center", spacing=10),
            ], horizontal_alignment="center", expand=True),
        ], horizontal_alignment="center", expand=True)

    def _cycle_text(self):
        return (
            f"Ciclo {self.cycle_count + 1}/{CYCLES_BEFORE_LONG_BREAK}"
            f"  ·  Pomodoros hoy: {self.total_pomodoros}"
        )

    # ─────────────────────────────────────────────────────────────────────────
    # Carga de tareas
    # ─────────────────────────────────────────────────────────────────────────

    def _load_tareas(self):
        try:
            tareas = self.db.query(Tarea).filter(
                Tarea.user_id == self.user.id,
                Tarea.completada == False
            ).all()
            # FIX Flet 0.84: PopupMenuItem ya no acepta text=, usa content=ft.Text(...)
            self.task_selector.items = [
                ft.PopupMenuItem(
                    content=ft.Text("General / Ninguna"),
                    on_click=lambda _: self._set_task(None, "General")
                )
            ]
            for t in tareas:
                self.task_selector.items.append(
                    ft.PopupMenuItem(
                        content=ft.Text(t.titulo),
                        on_click=lambda e, tid=t.id, title=t.titulo:
                            self._set_task(tid, title)
                    )
                )
        except Exception as ex:
            print(f"[Pomodoro] Error cargando tareas: {ex}")

    def _set_task(self, task_id, title):
        self.activity_input.value = title
        self.activity_input.data  = task_id
        self._pg.update()

    # ─────────────────────────────────────────────────────────────────────────
    # Controles del temporizador
    # ─────────────────────────────────────────────────────────────────────────

    def _start_timer(self, e):
        if not self.is_running:
            # Cancelar cualquier tarea anterior para evitar concurrencia
            if self.timer_task:
                self.timer_task.cancel()
            self.is_running = True
            self._set_duration_inputs_disabled(True)
            self.timer_task = self._pg.run_task(self._run_timer)
            self._pg.update()

    def _pause_timer(self, e):
        self.is_running = False
        self._set_duration_inputs_disabled(False)
        self._pg.update()

    def _reset_timer(self, e):
        self.is_running = False
        self._set_duration_inputs_disabled(False)
        if self.timer_task:
            self.timer_task.cancel()
            self.timer_task = None
        self.seconds = self._duration_for(self.mode)
        self.progress_ring.value = 1.0
        self._update_display()
        self._pg.update()

    def _set_duration_inputs_disabled(self, disabled: bool):
        self.focus_min_input.disabled = disabled
        self.short_break_min_input.disabled = disabled
        self.long_break_min_input.disabled = disabled

    def _on_duration_change(self, e):
        # Si se cambia la duración de la fase actual mientras el timer está
        # detenido, se refleja de inmediato en el conteo mostrado.
        if not self.is_running:
            self.seconds = self._duration_for(self.mode)
            self.progress_ring.value = 1.0
            self._update_display()
            self._pg.update()

    def _duration_for(self, mode: str) -> int:
        campo = {
            "focus": self.focus_min_input,
            "short_break": self.short_break_min_input,
            "long_break": self.long_break_min_input,
        }[mode]
        default_mins = {
            "focus": FOCUS_SECS, "short_break": SHORT_BREAK_SECS, "long_break": LONG_BREAK_SECS,
        }[mode] // 60
        try:
            minutos = max(1, int(campo.value))
        except (TypeError, ValueError):
            minutos = default_mins
        return minutos * 60

    def _skip_phase(self, e):
        """Salta la fase actual y avanza a la siguiente sin guardar sesión."""
        self.is_running = False
        if self.timer_task:
            self.timer_task.cancel()
            self.timer_task = None
        self._advance_mode(save=False)

    # ─────────────────────────────────────────────────────────────────────────
    # Loop asíncrono del temporizador
    # ─────────────────────────────────────────────────────────────────────────

    async def _run_timer(self):
        total_start = self._duration_for(self.mode)
        while self.seconds > 0 and self.is_running:
            await asyncio.sleep(1)
            self.seconds -= 1
            self._update_display()
            self.progress_ring.value = self.seconds / total_start
            self._pg.update()

        # ← CORRECCIÓN CRÍTICA: se ejecuta cuando el conteo llega a cero
        if self.seconds == 0:
            self._on_timer_finish()

    # ─────────────────────────────────────────────────────────────────────────
    # Lógica de ciclos
    # ─────────────────────────────────────────────────────────────────────────

    def _on_timer_finish(self):
        self.is_running = False

        if self.mode == "focus":
            self.total_pomodoros += 1
            self._save_session()
            self._send_alert("🍅 ¡Pomodoro terminado!", "Buen trabajo. Tómate un descanso.")
        elif self.mode == "short_break":
            self._send_alert("☕ Descanso terminado", "¡Es hora de volver a enfocarte!")
        elif self.mode == "long_break":
            self._send_alert("🌿 Descanso largo terminado", "¡Listo para un nuevo bloque!")

        self._advance_mode(save=True)

    def _advance_mode(self, save=True):
        """Avanza al siguiente estado del ciclo Pomodoro."""
        if self.mode == "focus":
            self.cycle_count += 1
            if self.cycle_count >= CYCLES_BEFORE_LONG_BREAK:
                self.cycle_count = 0
                self.mode = "long_break"
            else:
                self.mode = "short_break"
        else:
            self.mode = "focus"

        self._apply_mode_ui()

    def _apply_mode_ui(self):
        """Actualiza colores, etiqueta y tiempo según el modo actual."""
        info = STATES[self.mode]
        self.seconds                = self._duration_for(self.mode)
        self.mode_label.value       = info["label"]
        self.mode_label.color       = info["color"]
        self.timer_text.color       = info["color"]
        self.progress_ring.color    = info["color"]
        self.progress_ring.value    = 1.0
        self.cycle_label.value      = self._cycle_text()
        self._update_display()
        self._pg.update()

    def _update_display(self):
        mins, secs = divmod(self.seconds, 60)
        self.timer_text.value = f"{mins:02d}:{secs:02d}"

    # ─────────────────────────────────────────────────────────────────────────
    # Guardado en DB
    # ─────────────────────────────────────────────────────────────────────────

    def _save_session(self):
        try:
            tarea_id   = getattr(self.activity_input, "data", None)
            descripcion = (self.activity_input.value or "").strip() or "General"

            new_session = PomodoroSession(
                duracion=25,
                user_id=self.user.id,
                tarea_id=tarea_id,
                descripcion_tarea=descripcion
            )
            self.db.add(new_session)

            from services.gamification_service import GamificationService
            GamificationService.add_xp(self.user.id, 50)

            self.db.commit()
        except Exception as ex:
            print(f"[Pomodoro] Error guardando sesión: {ex}")
            try:
                self.db.rollback()
            except Exception:
                pass

    # ─────────────────────────────────────────────────────────────────────────
    # Notificaciones
    # ─────────────────────────────────────────────────────────────────────────

    def _send_alert(self, title, message):  # FIX: renombrado de _notify (conflicto con Flet interno)
        # ── 0. Sonido de alerta (en un hilo aparte para no congelar la UI) ───
        def _reproducir_sonido():
            try:
                import winsound, time
                for _ in range(3):
                    winsound.Beep(880, 150)
                    winsound.Beep(1046, 220)
                    time.sleep(0.25)
            except Exception:
                pass  # no es Windows / winsound no disponible — se omite sin romper nada

        import threading
        threading.Thread(target=_reproducir_sonido, daemon=True).start()

        # ── 1. Notificación in-app (SnackBar) ────────────────────────────────
        color = STATES[self.mode]["color"]
        try:
            show_snack(self._pg, ft.SnackBar(
                content=ft.Row([
                    ft.Icon(ft.icons.TIMER_OUTLINED, color="white"),
                    ft.Column([
                        ft.Text(title,   weight="bold", size=14, color="white"),
                        ft.Text(message, size=12,              color="white"),
                    ], spacing=2),
                ]),
                bgcolor=color,
                duration=6000,
            ))
        except Exception as ex:
            print(f"[Pomodoro] Error en SnackBar: {ex}")

        # ── 2. Notificación del sistema operativo (via plyer) ─────────────────
        try:
            from plyer import notification as plyer_notif
            plyer_notif.notify(
                title=title,
                message=message,
                app_name="Planificador Universal",
                timeout=8,
            )
        except Exception:
            pass  # plyer no instalado — solo se usa el SnackBar
