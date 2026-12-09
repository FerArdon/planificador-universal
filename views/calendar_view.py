import flet as ft
from datetime import datetime, timedelta
import calendar
from database import Evento, Tarea, get_session
from utils.snack import show_snack

class CalendarView(ft.Container):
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
        
        self.current_month = datetime.now().month
        self.current_year = datetime.now().year
        self.view_type = "month" # month, week, day

        self._init_ui()

    def _init_ui(self):
        self.month_year_text = ft.Text("", size=18, weight="bold", width=150, text_align="center")
        
        # Header with navigation
        self.calendar_header = ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=self.on_back, icon_color=self.theme["primary"]),
            ft.Text("Calendario", size=28, weight="bold", color=self.theme["text_primary"]),
            ft.Container(width=20),
            ft.IconButton(ft.icons.CHEVRON_LEFT, on_click=self._prev_period),
            self.month_year_text,
            ft.IconButton(ft.icons.CHEVRON_RIGHT, on_click=self._next_period),
            ft.Container(expand=True),
            ft.SegmentedButton(
                selected=["month"],          # FIX Flet 0.84: set{} → list[] (msgpack no serializa set)
                allow_multiple_selection=False,
                on_change=self._change_view_type,
                segments=[
                    ft.Segment(value="day",   label=ft.Text("Día")),
                    ft.Segment(value="week",  label=ft.Text("Semana")),
                    ft.Segment(value="month", label=ft.Text("Mes")),
                ]
            ),
            ft.IconButton(ft.icons.REFRESH, tooltip="Actualizar", on_click=lambda _: self._render_view()),
            ft.Button("Nuevo Evento", icon=ft.icons.ADD, on_click=self._show_add_event_dialog),  # FIX: ElevatedButton deprecado
            ft.IconButton(ft.icons.DOWNLOAD, tooltip="Exportar iCal", on_click=self._export_ical)
        ])

        self.calendar_grid = ft.Column(expand=True, spacing=10)
        
        self.content = ft.Column([
            self.calendar_header,
            ft.Container(height=20),
            self.calendar_grid
        ], expand=True)

        self._render_view()

    def _render_view(self):
        self.month_year_text.value = f"{calendar.month_name[self.current_month]} {self.current_year}"
        self.calendar_grid.controls.clear()

        if self.view_type == "month":
            self._render_month_view()
        elif self.view_type == "week":
            self._render_week_view()
        elif self.view_type == "day":
            self._render_day_view()
            
        self._pg.update()

    def _render_month_view(self):
        cal = calendar.monthcalendar(self.current_year, self.current_month)
        
        # Days of week header
        days_names = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        header_row = ft.Row([
            ft.Container(
                content=ft.Text(day, weight="bold", text_align="center", color=self.theme["text_secondary"]),
                expand=1,
                padding=10,
                border=ft.border.only(bottom=ft.border.BorderSide(1, self.theme["bg_medium"]))
            ) for day in days_names
        ], spacing=0)
        
        self.calendar_grid.controls.append(header_row)

        # Query events and tasks for the month
        start_date = datetime(self.current_year, self.current_month, 1)
        end_date = (start_date + timedelta(days=32)).replace(day=1) - timedelta(seconds=1)
        
        try:
            events = self.db.query(Evento).filter(Evento.user_id == self.user.id, Evento.fecha_inicio >= start_date, Evento.fecha_inicio <= end_date).all()
            tasks = self.db.query(Tarea).filter(Tarea.user_id == self.user.id, Tarea.fecha_entrega >= start_date, Tarea.fecha_entrega <= end_date).all()
        except:
            events, tasks = [], []

        for week in cal:
            week_row = ft.Row(expand=True, spacing=0)
            for day in week:
                if day == 0:
                    week_row.controls.append(ft.Container(expand=1, bgcolor="transparent"))
                else:
                    day_date = datetime(self.current_year, self.current_month, day)
                    day_events = [e for e in events if e.fecha_inicio.date() == day_date.date()]
                    day_tasks = [t for t in tasks if t.fecha_entrega and t.fecha_entrega.date() == day_date.date()]
                    
                    is_today = (day_date.date() == datetime.now().date())
                    
                    cell_content = ft.Column([
                        ft.Container(
                            content=ft.Text(str(day), weight="bold" if is_today else "normal", color="black" if is_today else self.theme["text_primary"]),
                            bgcolor=self.theme["primary"] if is_today else "transparent",
                            width=24, height=24, border_radius=12, alignment=ft.Alignment(0, 0)
                        ),
                        ft.Column([
                            self._build_event_badge(e.titulo, e.color or self.theme["info"]) for e in day_events
                        ] + [
                            self._build_event_badge(f"📎 {t.titulo}", self.theme["accent"]) for t in day_tasks
                        ], spacing=2, scroll=ft.ScrollMode.HIDDEN)
                    ], spacing=5, alignment="start", expand=True)

                    week_row.controls.append(
                        ft.Container(
                            content=cell_content,
                            expand=1,
                            padding=5,
                            border=ft.border.all(0.5, "rgba(255,255,255,0.05)"),
                            bgcolor="rgba(255,255,255,0.02)" if not is_today else "rgba(212, 175, 55, 0.05)",
                            on_click=lambda e, d=day: self._on_day_click(d)
                        )
                    )
            self.calendar_grid.controls.append(week_row)

    def _render_week_view(self):
        # Calculate start of current week
        today = datetime.now().date().replace(year=self.current_year, month=self.current_month, day=1) # Fallback ref
        # For simplicity, let's just show current week based on system time if it matches month, else 1st week
        if today.month == datetime.now().month:
            today = datetime.now()
        start_of_week = today - timedelta(days=today.weekday())
        
        days_names = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
        
        # Header
        header = ft.Row([
            ft.Container(content=ft.Text(d, weight="bold", color=self.theme["text_secondary"]), expand=1, padding=5) 
            for d in days_names
        ])
        self.calendar_grid.controls.append(header)

        # Body
        body_row = ft.Row(expand=True)
        for i in range(7):
            current_day = start_of_week + timedelta(days=i)
            events = self._get_events_for_day(current_day)
            
            day_col = ft.Column([
                ft.Text(str(current_day.day), size=20, weight="bold", color=self.theme["primary"] if current_day.date() == datetime.now().date() else self.theme["text_primary"]),
                ft.Column([self._build_event_badge(e.titulo, e.color) for e in events], spacing=5)
            ], expand=1, alignment="start")
            
            body_row.controls.append(
                ft.Container(content=day_col, expand=1, border=ft.border.only(right=ft.border.BorderSide(1, "rgba(255,255,255,0.1)")), padding=10)
            )
            
        self.calendar_grid.controls.append(body_row)

    def _render_day_view(self):
        today = datetime.now()
        events = self._get_events_for_day(today)
        
        # Header with Refresh
        self.calendar_grid.controls.append(
            ft.Row([
                ft.Text(f"{today.strftime('%A, %d %B %Y')}", size=24, weight="bold", color=self.theme["text_primary"]),
                ft.Container(expand=True),
                ft.Text("Hoy", color=self.theme["accent"], weight="bold")
            ])
        )
        
        timeline = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
        
        # Render hours
        for hour in range(6, 23): # 6 AM to 11 PM
            time_str = f"{hour:02d}:00"
            
            # Find events in this hour
            hour_events = []
            for e in events:
                if e.fecha_inicio.hour == hour:
                    duration = (e.fecha_fin - e.fecha_inicio).seconds / 3600 if e.fecha_fin else 1
                    hour_events.append((e, duration))

            row_content = [
                ft.Text(time_str, width=60, color=self.theme["text_secondary"], size=12),
                ft.Container(width=1, bgcolor="rgba(255,255,255,0.1)", height=50) # Vertical line
            ]
            
            # Event Blocks
            events_col = ft.Column(spacing=2, expand=True)
            if hour_events:
                for ev, dur in hour_events:
                    events_col.controls.append(
                        ft.Container(
                            content=ft.Column([
                                ft.Text(ev.titulo, weight="bold", size=12, color="white", no_wrap=True),
                                ft.Text(f"{ev.fecha_inicio.strftime('%H:%M')} - {ev.fecha_fin.strftime('%H:%M') if ev.fecha_fin else '...'}", size=10, color="white", opacity=0.8)
                            ], spacing=0),
                            bgcolor=ev.color or self.theme["primary"],
                            border_radius=6,
                            padding=5,
                            height=max(40, int(dur * 50) - 5), # Scale height approx
                            opacity=0.9
                        )
                    )
            
            row_content.append(events_col)
            
            timeline.controls.append(
                ft.Container(
                    content=ft.Row(row_content, spacing=10, vertical_alignment="start"),
                    height=50,
                    border=ft.border.only(bottom=ft.border.BorderSide(1, "rgba(255,255,255,0.05)"))
                )
            )

        self.calendar_grid.controls.append(timeline)

    def _get_events_for_day(self, date_obj):
        # Helper to query DB (simplified for brevity)
        start = date_obj.replace(hour=0, minute=0, second=0)
        end = date_obj.replace(hour=23, minute=59, second=59)
        return self.db.query(Evento).filter(Evento.user_id == self.user.id, Evento.fecha_inicio >= start, Evento.fecha_inicio <= end).all()

    def _build_event_badge(self, text, color):
        return ft.Container(
            content=ft.Text(text, size=10, color="white", weight="bold", overflow=ft.TextOverflow.ELLIPSIS, no_wrap=True),
            bgcolor=color,
            padding=ft.padding.symmetric(horizontal=5, vertical=2),
            border_radius=4,
        )

    def _prev_period(self, e):
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self._render_view()

    def _next_period(self, e):
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self._render_view()

    def _change_view_type(self, e):
        self.view_type = list(e.control.selected)[0]
        self._render_view()

    def _on_day_click(self, day):
        clicked_date = datetime(self.current_year, self.current_month, day)
        self._show_add_event_dialog(None, preset_date=clicked_date)

    def _show_add_event_dialog(self, e, preset_date=None):
        title_field = ft.TextField(label="Título del Evento", border_color=self.theme["primary"])
        tipo_dropdown = ft.Dropdown(
            label="Categoría",
            options=[
                ft.dropdown.Option("Trabajo"),
                ft.dropdown.Option("Social"),
                ft.dropdown.Option("Personal"),
                ft.dropdown.Option("Salud"),
            ],
            value="Trabajo",
            expand=True
        )

        # Fecha: selector real en vez de usar siempre la fecha de hoy
        initial_date = preset_date or datetime.now()
        selected_date = {"value": initial_date}

        date_picker = ft.DatePicker(
            value=initial_date,
            first_date=datetime(self.current_year - 5, 1, 1),
            last_date=datetime(self.current_year + 5, 12, 31),
        )

        date_field = ft.TextField(
            label="Fecha",
            value=initial_date.strftime("%d/%m/%Y"),
            read_only=True,
            border_color=self.theme["primary"],
            suffix_icon=ft.icons.CALENDAR_MONTH,
            on_click=lambda _: self._pg.show_dialog(date_picker),
        )

        def on_date_change(ev):
            if date_picker.value:
                selected_date["value"] = date_picker.value
                date_field.value = date_picker.value.strftime("%d/%m/%Y")
                date_field.update()

        date_picker.on_change = on_date_change

        # Time Inputs
        start_time_field = ft.TextField(label="Inicio (HH:MM)", value="09:00", width=120, hint_text="09:00")
        end_time_field = ft.TextField(label="Fin (HH:MM)", value="10:00", width=120, hint_text="10:00")

        def save_event(ev):
            if title_field.value:
                try:
                    # Parse times
                    sh, sm = map(int, start_time_field.value.split(":"))
                    eh, em = map(int, end_time_field.value.split(":"))

                    base_date = selected_date["value"]
                    start_dt = base_date.replace(hour=sh, minute=sm, second=0, microsecond=0)
                    end_dt = base_date.replace(hour=eh, minute=em, second=0, microsecond=0)

                    new_event = Evento(
                        titulo=title_field.value,
                        tipo=tipo_dropdown.value,
                        fecha_inicio=start_dt,
                        fecha_fin=end_dt,
                        user_id=self.user.id,
                        color=self.theme["primary"] if tipo_dropdown.value == "Trabajo" else self.theme["info"]
                    )
                    self.db.add(new_event)
                    self.db.commit()
                    self._render_view()
                    self._close_dialog()
                    show_snack(self._pg, ft.SnackBar(content=ft.Text("✅ Evento guardado"), bgcolor=self.theme["success"]))
                except ValueError:
                    show_snack(self._pg, ft.SnackBar(content=ft.Text("❌ Formato de hora inválido (Use HH:MM)"), bgcolor=self.theme["error"]))

        self._current_dialog = ft.AlertDialog(
            title=ft.Text("Nuevo Evento"),
            content=ft.Column([
                title_field,
                tipo_dropdown,
                date_field,
                ft.Text("Horario:", size=14, color=self.theme["text_secondary"]),
                ft.Row([start_time_field, end_time_field])
            ], tight=True),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.Button("Guardar", on_click=save_event, bgcolor=self.theme["primary"], color="black")
            ]
        )
        self._pg.show_dialog(self._current_dialog)

    def _close_dialog(self):
        if hasattr(self, "_current_dialog") and self._current_dialog:
            self._pg.pop_dialog()

    def _export_ical(self, e):
        try:
            from icalendar import Calendar, Event
            cal = Calendar()
            events = self.db.query(Evento).filter(Evento.user_id == self.user.id).all()
            for e in events:
                ie = Event()
                ie.add('summary', e.titulo)
                ie.add('dtstart', e.fecha_inicio)
                cal.add_component(ie)
            
            self._pg.show_dialog(ft.SnackBar(content=ft.Text("📅 Exportación iCal generada (Simulado)")))
        except:
            pass
