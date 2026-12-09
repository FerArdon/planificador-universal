import flet as ft
import matplotlib.pyplot as plt
import numpy as np
from components.matplotlib_chart import MatplotlibChart
from datetime import datetime
from database import RuedaVida
from utils.snack import show_snack

class WheelOfLifeView(ft.Container):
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

        self.categories = ['Salud', 'Dinero', 'Amor', 'Trabajo', 'Ocio', 'Crecimiento', 'Familia', 'Entorno']
        self.values = [5] * 8
        self.sliders = []
        self.labels = []
        self.comparacion_values = None # Para overlay del historial

        self._init_ui()

    def _init_ui(self):
        # Header
        header = ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=self.on_back, icon_color=self.theme["primary"]),
            ft.Text("Rueda de la Vida", size=28, weight="bold", color=self.theme["text_primary"]),
        ], spacing=10)

        # Matplotlib Figure
        self.fig, self.ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True), facecolor="none")
        self.chart = MatplotlibChart(self.fig, expand=True)

        # Sliders Column
        slider_controls = []
        for i, cat in enumerate(self.categories):
            s = ft.Slider(
                min=1, max=10, divisions=9, value=5,
                label="{value}",
                on_change=lambda e, idx=i: self._on_slider_change(idx, e.control.value),
                active_color=self.theme["primary"]
            )
            self.sliders.append(s)
            label = ft.Text(f"{cat}: {int(s.value)}/10", color=self.theme["text_primary"], size=14)
            self.labels.append(label)
            slider_controls.append(
                ft.Column([
                    label,
                    s
                ], spacing=0)
            )

        # Suggestions section
        self.suggestions_text = ft.Text("Evalúa tus áreas para recibir sugerencias.", color=self.theme["text_secondary"], italic=True)
        
        # Action Buttons
        save_btn = ft.Button(
            "Guardar Evaluación",
            bgcolor=self.theme["primary"],
            color="black",
            icon=ft.icons.SAVE,
            on_click=self._save_evaluation
        )

        history_btn = ft.OutlinedButton(
            "Ver Historial",
            on_click=self._show_history_dialog,
            style=ft.ButtonStyle(color=self.theme["text_primary"])
        )

        # Layout
        self.content = ft.Column([
            header,
            ft.Container(height=20),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("Evaluación Actual", size=20, weight="bold", color=self.theme["primary"]),
                        ft.Container(height=10),
                        *slider_controls,
                        ft.Container(height=20),
                        ft.Row([save_btn, history_btn], spacing=10)
                    ]),
                    bgcolor=self.theme["bg_medium"],
                    padding=25,
                    border_radius=15,
                    width=400
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Visualización Radial", size=20, weight="bold", color=self.theme["primary"]),
                        ft.Container(content=self.chart, alignment=ft.Alignment(0, 0), height=450),
                        ft.Container(height=10),
                        ft.Text("Sugerencias de Mejora", size=16, weight="bold", color=self.theme["accent"]),
                        self.suggestions_text
                    ]),
                    bgcolor=self.theme["bg_medium"],
                    padding=25,
                    border_radius=15,
                    expand=True
                )
            ], vertical_alignment="start", spacing=30)
        ], scroll=ft.ScrollMode.AUTO)

        self._update_chart()

    def _on_slider_change(self, idx, val):
        self.values[idx] = int(val)
        # Update text label for the specific slider
        self.labels[idx].value = f"{self.categories[idx]}: {int(val)}/10"
        self._update_chart()
        self._update_suggestions()
        self.update()

    def _update_chart(self):
        self.ax.clear()
        self.ax.set_facecolor("none")
        
        angles = np.linspace(0, 2 * np.pi, len(self.categories), endpoint=False).tolist()
        values = self.values + [self.values[0]]
        angles += [angles[0]]

        self.ax.fill(angles, values, color=self.theme["primary"], alpha=0.3)
        self.ax.plot(angles, values, color=self.theme["primary"], linewidth=2, label="Actual")
        
        # Overlay del historial si existe
        if self.comparacion_values:
            comp_values = self.comparacion_values + [self.comparacion_values[0]]
            self.ax.plot(angles, comp_values, color=self.theme["accent"], linewidth=2, linestyle="--", label="Anterior")
            self.ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize='small', facecolor=self.theme["bg_medium"], labelcolor=self.theme["text_primary"])
        
        self.ax.set_yticklabels([])
        self.ax.set_xticks(angles[:-1])
        self.ax.set_xticklabels(self.categories, color=self.theme["text_primary"], size=10)
        
        self.ax.set_ylim(0, 10)
        for spine in self.ax.spines.values(): spine.set_edgecolor(self.theme["bg_medium"])
        
        try:
            # Flet 0.84+ lanzará RuntimeError si consultamos .page prematuramente.
            # Si lo hace, lo ignoramos (pass), ya que se renderizará solo al inicio.
            if self.chart.page:
                self.chart.update()
        except RuntimeError:
            pass

    def _update_suggestions(self):
        indices = [i for i, v in enumerate(self.values) if v <= 4]
        if not indices:
            self.suggestions_text.value = "¡Increíble! Mantén ese balance en todas las áreas. ✨"
        else:
            low_cats = [self.categories[i] for i in indices]
            self.suggestions_text.value = f"Enfoque recomendado: {', '.join(low_cats)}. Considera establecer una meta pequeña para cada una esta semana."

    def _save_evaluation(self, e):
        try:
            new_eval = RuedaVida(
                salud=self.values[0],
                dinero=self.values[1],
                amor=self.values[2],
                trabajo=self.values[3],
                ocio=self.values[4],
                crecimiento=self.values[5],
                familia=self.values[6],
                entorno=self.values[7],
                user_id=self.user.id
            )
            self.db.add(new_eval)
            self.db.commit()
            
            # Add XP after saving
            from services.gamification_service import GamificationService
            GamificationService.add_xp(self.user.id, 100)
            GamificationService.unlock_achievement(self.user.id, "arquitecto")
            
            show_snack(self._pg, ft.SnackBar(content=ft.Text("✅ Evaluación guardada exitosamente (+100 XP)")))
        except Exception as ex:
            show_snack(self._pg, ft.SnackBar(content=ft.Text(f"❌ Error al guardar: {ex}")))

    def _show_history_dialog(self, e):
        evaluaciones = self.db.query(RuedaVida).filter(
            RuedaVida.user_id == self.user.id
        ).order_by(RuedaVida.fecha.desc()).all()

        list_items = []
        if not evaluaciones:
            list_items.append(ft.Text("No hay evaluaciones previas.", italic=True))
        else:
            for ev in evaluaciones:
                promedio = sum([ev.salud, ev.dinero, ev.amor, ev.trabajo, ev.ocio, ev.crecimiento, ev.familia, ev.entorno]) / 8
                list_items.append(
                    ft.ListTile(
                        leading=ft.Icon(ft.icons.CALENDAR_TODAY, color=self.theme["primary"]),
                        title=ft.Text(f"Evaluación: {ev.fecha.strftime('%d %b %Y')}"),
                        subtitle=ft.Text(f"Promedio: {promedio:.1f}/10"),
                        trailing=ft.TextButton("Comparar", on_click=lambda e, val=ev: self._cargar_comparacion(val)),
                        bgcolor=self.theme["bg_medium"],
                    )
                )

        self._current_dialog = ft.AlertDialog(
            title=ft.Text("Historial de Evaluaciones"),
            content=ft.Container(
                content=ft.Column(list_items, scroll=ft.ScrollMode.AUTO, tight=True),
                width=400,
                height=300
            ),
            actions=[
                ft.TextButton("Cerrar", on_click=lambda _: self._close_dialog()),
                ft.TextButton("Limpiar Comparación", icon=ft.icons.LAYERS_CLEAR, on_click=lambda _: self._limpiar_comparacion())
            ]
        )
        self._pg.show_dialog(self._current_dialog)

    def _cargar_comparacion(self, ev):
        self.comparacion_values = [
            ev.salud, ev.dinero, ev.amor, ev.trabajo,
            ev.ocio, ev.crecimiento, ev.familia, ev.entorno
        ]
        self._update_chart()
        self._close_dialog()
        self._pg.show_dialog(ft.SnackBar(content=ft.Text(f"Comparando con evaluación de {ev.fecha.strftime('%d/%m/%Y')}")))

    def _limpiar_comparacion(self):
        self.comparacion_values = None
        self._update_chart()
        self._close_dialog()

    def _close_dialog(self):
        if hasattr(self, "_current_dialog") and self._current_dialog:
            self._pg.pop_dialog()
