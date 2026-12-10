import flet as ft


class TutorialView(ft.Container):
    """Guía de uso embebida en la app: capturas reales de cada pantalla
    con una explicación de qué hace cada campo y cada botón."""

    def __init__(self, page, theme, on_navigate, on_back, db, user):
        super().__init__()
        self._pg = page
        self.theme = theme

        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30

        header = ft.Row([
            ft.IconButton(
                icon=ft.icons.ARROW_BACK,
                icon_color=theme["primary"],
                on_click=on_back,
            ),
            ft.Text("Tutorial de Uso", size=28, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
        ], spacing=10)

        subtitle = ft.Text(
            "Qué hace cada campo y cada botón, pantalla por pantalla.",
            size=14, color=theme["text_secondary"],
        )

        sections = [
            self._seccion(
                "Inicio (Dashboard)",
                "tutorial/dashboard.jpg",
                [
                    ("Saludo y racha (🔥 X DÍAS)", "Muestra tu saludo del día y cuántos días seguidos has usado la app. El botón ↻ recalcula el resumen."),
                    ("Botones rápidos (Tarea / Dinero / Diario / Nota)", "Abren un formulario rápido para crear ese elemento sin salir del Inicio."),
                    ("Balance de Tareas", "Resumen de cuántas tareas tienes pendientes y completadas."),
                    ("Trabajar ahora", "Te sugiere la tarea más urgente del momento."),
                    ("Rendimiento Semanal", "Gráfico de tu actividad día por día en la semana actual."),
                    ("Calendario (mini)", "Vista rápida del mes; haz clic en un día para ir al Calendario completo."),
                    ("Clima y Enfoque", "Pronóstico del día y una recomendación según el clima."),
                    ("Salud Hoy", "Seguimiento rápido de agua y horas de sueño."),
                ],
            ),
            self._seccion(
                "Gestión de Tareas",
                "tutorial/tareas.jpg",
                [
                    ("Campo \"Escribe una nueva tarea...\"", "Aquí escribes el texto de la tarea nueva."),
                    ("Botón ⭐", "Usa inteligencia artificial para pulir/mejorar el título que escribiste."),
                    ("Dropdown \"Asignar a (...)\"", "Elige a un miembro del equipo para delegarle la tarea (opcional)."),
                    ("Botón \"+ Agregar Tarea\"", "Guarda la tarea en tu lista."),
                    ("Pestañas \"Mis Tareas\" / \"Asignadas a mí\"", "Cambia entre las tareas que creaste y las que otros te asignaron."),
                    ("Casilla de la tarea", "Márcala para darla por completada."),
                    ("Ícono de bote de basura", "Elimina la tarea de forma permanente."),
                ],
            ),
            self._seccion(
                "Calendario",
                "tutorial/calendario.jpg",
                [
                    ("Flechas ‹ ›", "Mueven el calendario al mes anterior o siguiente."),
                    ("Pestañas Día / Semana / Mes", "Cambian cómo se muestra el calendario."),
                    ("Botón ↻", "Refresca los eventos mostrados."),
                    ("Botón \"+ Nuevo Evento\"", "Crea un evento nuevo en la fecha seleccionada."),
                    ("Ícono de descarga", "Exporta tu calendario a un archivo .ics que puedes importar en otras apps."),
                    ("Clic en un día", "Abre ese día para ver o agregar eventos."),
                ],
            ),
            self._seccion(
                "Pomodoro",
                "tutorial/pomodoro.jpg",
                [
                    ("Círculo con el tiempo", "Cuenta regresiva del bloque actual: Concentración o Descanso."),
                    ("▶ / ⏸ / ↺ / ⏭", "Iniciar, pausar, reiniciar o saltar al siguiente bloque del ciclo."),
                    ("\"Ciclo X/4 · Pomodoros hoy\"", "Cuántos bloques llevas del ciclo actual y cuántos pomodoros completaste hoy."),
                    ("Campos Enfoque / Descanso corto / Descanso largo (min)", "Define cuántos minutos dura cada tipo de bloque."),
                    ("\"¿En qué vas a enfocarte?\"", "Anota el objetivo de este bloque de concentración."),
                    ("Ícono de lista", "Ver el historial de tus sesiones anteriores."),
                ],
            ),
            self._seccion(
                "Mi Perfil",
                "tutorial/perfil.jpg",
                [
                    ("Nombre Completo", "Tu nombre visible dentro de la app."),
                    ("Ruta de Foto / Buscar...", "Elige una imagen de tu equipo para usarla como foto de perfil."),
                    ("Gemini o Groq API Key", "Pega aquí tu propia llave de IA para usar las funciones de inteligencia artificial (mejorar tareas, chat, insights). El ícono de ojo la muestra u oculta."),
                    ("Pregunta de seguridad", "Configúrala una vez para poder recuperar tu contraseña tú mismo si la olvidas, sin depender del desarrollador."),
                ],
            ),
        ]

        content_list = [header, subtitle, ft.Container(height=10)]
        for s in sections:
            content_list.append(s)
            content_list.append(ft.Container(height=20))

        self.content = ft.Column(
            content_list,
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
        )

    def _seccion(self, titulo, imagen, items):
        filas = []
        for label, desc in items:
            filas.append(
                ft.Row(
                    [
                        ft.Icon(ft.icons.CHEVRON_RIGHT, color=self.theme["primary"], size=18),
                        ft.Column(
                            [
                                ft.Text(label, size=14, weight="bold", color=self.theme["text_primary"]),
                                ft.Text(desc, size=13, color=self.theme["text_secondary"]),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                )
            )

        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(titulo, size=20, weight="bold", color=self.theme["primary"]),
                    ft.Container(height=8),
                    ft.Container(
                        content=ft.Image(
                            src=imagen,
                            fit=ft.BoxFit.CONTAIN,
                            border_radius=10,
                        ),
                        border=ft.border.all(1, self.theme["bg_medium"]),
                        border_radius=10,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    ),
                    ft.Container(height=12),
                    ft.Column(filas, spacing=14),
                ],
                spacing=0,
            ),
            bgcolor=self.theme["bg_light"],
            padding=20,
            border_radius=12,
        )
