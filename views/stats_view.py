import flet as ft
import random
import matplotlib.pyplot as plt
from components.matplotlib_chart import MatplotlibChart
import numpy as np
from datetime import datetime, timedelta
from database import Tarea, Finanza
from utils.snack import show_snack


class StatsView(ft.Container):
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

        # Header
        header = ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=on_back, icon_color=theme["primary"]),
            ft.Text("Estadísticas y Análisis", size=28, weight="bold", color=theme["text_primary"]),
        ], spacing=10)

        # ── FIX Flet 0.84: ft.Tab ya no acepta content= ──────────────────────
        # Patrón "Contenedor Reactivo": las pestañas son solo etiquetas;
        # el cuerpo se gestiona en self.content_container y se intercambia
        # mediante el callback on_change.
        self.tab_views = [
            self._productivity_tab(),
            self._finances_tab(),
        ]

        self.content_container = ft.Container(
            content=self.tab_views[0],
            expand=True,
        )

        def on_tab_change(e):
            idx = e.control.selected_index
            self.content_container.content = self.tab_views[idx]
            self.content_container.update()

        self.tabs_bar = ft.Tabs(
            content=ft.TabBar(
                tabs=[
                    ft.Tab(label="Productividad"),
                    ft.Tab(label="Finanzas"),
                ],
                label_color=theme["primary"],
                unselected_label_color=theme["text_secondary"],
                divider_color="transparent",
            ),
            length=2,
            selected_index=0,
            animation_duration=300,
            on_change=on_tab_change,
        )
        # ─────────────────────────────────────────────────────────────────────

        self.content = ft.Column([
            header,
            ft.Container(height=20),
            self.tabs_bar,
            self.content_container,
        ], expand=True)

    # ── Contenidos de cada pestaña ────────────────────────────────────────────

    def _productivity_tab(self):
        fig1, ax1 = plt.subplots(figsize=(6, 4), facecolor="none")
        ax1.set_facecolor("none")
        days = [(datetime.now() - timedelta(days=i)).strftime("%a") for i in range(7)][::-1]
        completed = [random.randint(2, 8) for _ in range(7)]
        ax1.bar(days, completed, color=self.theme["primary"])
        ax1.set_title("Tareas Completadas (Últimos 7 días)", color=self.theme["text_primary"])
        ax1.tick_params(colors=self.theme["text_secondary"])
        for spine in ax1.spines.values():
            spine.set_edgecolor(self.theme["bg_medium"])

        fig2, ax2 = plt.subplots(figsize=(10, 2), facecolor="none")
        ax2.set_facecolor("none")
        data = np.random.randint(0, 5, size=(7, 20))
        ax2.imshow(data, cmap="YlGn")
        ax2.set_title("Mapa de Calor de Actividad", color=self.theme["text_primary"])
        ax2.axis("off")

        return ft.Column([
            ft.Row([
                self._card("Progreso Semanal", MatplotlibChart(fig1, expand=True), expand=1),
            ], height=400),
            self._card("Actividad Anual (Estilo GitHub)", MatplotlibChart(fig2, expand=True)),
        ], scroll=ft.ScrollMode.AUTO, spacing=20)

    def _finances_tab(self):
        trans = self.db.query(Finanza).filter(
            Finanza.user_id == self.user.id, Finanza.tipo == "Egreso"
        ).all()

        if not trans:
            return ft.Container(
                content=ft.Text("Sin datos financieros para mostrar", color=self.theme["text_secondary"]),
                alignment=ft.Alignment(0, 0),
            )

        cat_data = {}
        for t in trans:
            cat = t.categoria or "Otros"
            cat_data[cat] = cat_data.get(cat, 0) + t.monto

        fig, ax = plt.subplots(figsize=(6, 6), facecolor="none")
        ax.set_facecolor("none")
        colors = [self.theme["primary"], self.theme["info"], self.theme["accent"], self.theme["error"]]
        ax.pie(cat_data.values(), labels=cat_data.keys(), autopct="%1.1f%%",
               colors=colors, textprops={"color": self.theme["text_primary"]})
        ax.set_title("Gastos por Categoría", color=self.theme["text_primary"])

        fig_trend, ax_trend = plt.subplots(figsize=(6, 4), facecolor="none")
        ax_trend.set_facecolor("none")
        months = ["Ene", "Feb", "Mar", "Abr", "May"]
        ax_trend.plot(months, [1200, 1300, 1100, 1500, 1400], label="Ingresos",
                      color=self.theme["success"], marker="o")
        ax_trend.plot(months, [800, 950, 700, 1100, 900], label="Egresos",
                      color=self.theme["error"], marker="o")
        ax_trend.legend()
        ax_trend.set_title("Tendencias Mensuales", color=self.theme["text_primary"])
        ax_trend.tick_params(colors=self.theme["text_secondary"])

        return ft.Row([
            self._card("Distribución de Gastos", MatplotlibChart(fig, expand=True), expand=1),
            self._card("Ingresos vs Egresos", MatplotlibChart(fig_trend, expand=True), expand=1),
        ], height=500, spacing=20)

    # ── Helper ────────────────────────────────────────────────────────────────

    def _card(self, title, content, expand=False):
        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Text(title, size=18, weight="bold", color=self.theme["primary"]),
                    ft.IconButton(
                        ft.icons.DOWNLOAD,
                        on_click=lambda _: show_snack(self._pg, 
                            ft.SnackBar(content=ft.Text(f"Exportando {title} como PNG..."))
                        ),
                        icon_size=16,
                        tooltip="Exportar PNG",
                    ),
                ], alignment="spaceBetween"),
                ft.Container(height=10),
                content,
            ]),
            bgcolor=self.theme["bg_medium"],
            padding=20,
            border_radius=15,
            expand=expand,
        )
