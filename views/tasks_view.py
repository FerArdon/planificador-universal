import asyncio
import flet as ft
from datetime import datetime
from utils.snack import show_snack

class TasksView(ft.Container):
    def __init__(self, page, theme, on_navigate, on_back, db, user):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.db = db
        self.user = user
        
        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30
        
        # Header
        header = ft.Row([
            ft.IconButton(
                icon=ft.icons.ARROW_BACK,
                icon_color=theme["primary"],
                on_click=on_back
            ),
            ft.Text("Gestión de Tareas", size=28, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
        ], spacing=10)
        
        # Input para nueva tarea
        self.nueva_tarea_input = ft.TextField(
            hint_text="Escribe una nueva tarea...",
            border_color=theme["accent"],
            color=theme["text_primary"],
            expand=True,
            on_submit=self.agregar_tarea
        )

        # Asignación ligera: solo entre cuentas de esta misma base de datos local
        # (p.ej. varias personas usando la app en la misma computadora).
        from database import User
        self._otros_usuarios = self.db.query(User).filter(User.id != self.user.id).all()
        self._usuario_por_nombre = {u.username: u.id for u in self._otros_usuarios}
        self.asignar_dropdown = ft.Dropdown(
            hint_text="Asignar a (yo mismo)",
            options=[ft.dropdown.Option(u.username) for u in self._otros_usuarios],
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=180,
        )

        add_button = ft.Button(                # FIX Flet 0.84: ElevatedButton deprecado
            "Agregar Tarea",
            icon=ft.icons.ADD,
            bgcolor=theme["primary"],
            color="#000000",
            on_click=self.agregar_tarea
        )

        magic_btn = ft.IconButton(
            icon=ft.icons.STARS,          # FIX Flet 0.84: string posicional → icon=ft.Icons.XXX
            icon_color=theme["primary"],
            tooltip="Transformar a título creativo",
            on_click=self.mejorar_titulo_ai
        )

        input_row = ft.Row([self.nueva_tarea_input, magic_btn, self.asignar_dropdown, add_button], spacing=10, wrap=True)

        # Filtro: mis tareas vs. las que alguien más me asignó
        self.filtro = "mias"

        def _set_filtro(valor):
            def handler(e):
                self.filtro = valor
                self._actualizar_botones_filtro()
                self.cargar_tareas()
                self._pg.update()
            return handler

        self.btn_filtro_mias = ft.OutlinedButton("Mis Tareas", on_click=_set_filtro("mias"))
        self.btn_filtro_asignadas = ft.OutlinedButton("Asignadas a mí", on_click=_set_filtro("asignadas"))
        self.filtro_indicador = ft.Text("", size=13, color=theme["primary"], weight="bold")
        filtro_row = ft.Row([self.btn_filtro_mias, self.btn_filtro_asignadas, self.filtro_indicador], spacing=10)

        # Lista de tareas
        self.tareas_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)
        self._actualizar_botones_filtro()
        self.cargar_tareas()

        # Contenido
        self.content = ft.Column([
            header,
            ft.Container(height=20),
            input_row,
            ft.Container(height=15),
            filtro_row,
            ft.Container(height=15),
            self.tareas_list,
        ], scroll=ft.ScrollMode.AUTO, spacing=0)

    def _actualizar_botones_filtro(self):
        self.filtro_indicador.value = (
            "← Mostrando: Mis Tareas" if self.filtro == "mias" else "← Mostrando: Asignadas a mí"
        )
        try:
            if self.filtro_indicador.page:
                self.filtro_indicador.update()
        except RuntimeError:
            pass  # el control aún no se agregó a la página (primera carga en __init__)
    
    def cargar_tareas(self):
        from database import Tarea
        self.tareas_list.controls.clear()

        if self.filtro == "asignadas":
            tareas = self.db.query(Tarea).filter(
                Tarea.asignado_a_id == self.user.id,
                Tarea.user_id != self.user.id,
            ).all()
            vacio_msg = "Nadie te ha asignado tareas todavía."
        else:
            tareas = self.db.query(Tarea).filter(Tarea.user_id == self.user.id).all()
            vacio_msg = "No hay tareas. ¡Agrega una para empezar!"

        if not tareas:
            self.tareas_list.controls.append(
                ft.Text(vacio_msg, color=self.theme["text_secondary"], italic=True)
            )
        else:
            for tarea in tareas:
                self.tareas_list.controls.append(self._crear_tarea_card(tarea))

    def _crear_tarea_card(self, tarea):
        sub_textos = []
        if tarea.etiqueta:
            sub_textos.append(ft.Text(tarea.etiqueta, color=self.theme["accent"], size=12))
        if self.filtro == "asignadas" and tarea.user:
            sub_textos.append(ft.Text(f"Asignada por {tarea.user.username}", color=self.theme["text_secondary"], size=12))
        elif self.filtro == "mias" and tarea.asignado_a_id and tarea.asignado_a_id != self.user.id and tarea.asignado_a:
            sub_textos.append(ft.Text(f"Asignada a {tarea.asignado_a.username}", color=self.theme["text_secondary"], size=12))

        return ft.Container(
            content=ft.Row([
                ft.Checkbox(
                    value=tarea.completada,
                    on_change=lambda e, t=tarea: self.toggle_tarea(t)
                ),
                ft.Column([
                    ft.Text(
                        tarea.titulo,
                        color=self.theme["text_primary"] if not tarea.completada else self.theme["text_secondary"],
                        weight=ft.FontWeight.W_500,
                        style=ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH) if tarea.completada else None
                    ),
                    *sub_textos,
                ], expand=True, spacing=5),
                ft.IconButton(
                    icon=ft.icons.DELETE_OUTLINE,
                    icon_color=self.theme["error"],
                    on_click=lambda e, t=tarea: self.eliminar_tarea(t)
                )
            ], spacing=10, alignment=ft.MainAxisAlignment.START),
            bgcolor=self.theme["bg_medium"],
            padding=15,
            border_radius=8,
        )

    def agregar_tarea(self, e):
        if self.nueva_tarea_input.value.strip():
            from database import Tarea
            asignado_id = self._usuario_por_nombre.get(self.asignar_dropdown.value, self.user.id)
            nueva = Tarea(
                titulo=self.nueva_tarea_input.value.strip(),
                user_id=self.user.id,
                asignado_a_id=asignado_id,
            )
            self.db.add(nueva)
            self.db.commit()
            self.nueva_tarea_input.value = ""
            self.asignar_dropdown.value = None
            self.cargar_tareas()
            self._pg.update()

    async def mejorar_titulo_ai(self, e):
        boring_title = self.nueva_tarea_input.value.strip()
        if not boring_title:
            show_snack(self._pg, ft.SnackBar(content=ft.Text("Escribe algo primero para transformarlo.")))
            return

        show_snack(self._pg, ft.SnackBar(content=ft.Text("🪄 Transformando título... (puede tardar unos 10-15 s)")))
        from ai_core import ask_assistant
        prompt = f"Convierte este título de tarea aburrido '{boring_title}' en uno creativo y motivador para FER. Responde SOLO con el nuevo título."
        contexto = "CONTEXTO: Estás ayudando a un ingeniero forestal y desarrollador a ser más productivo."
        try:
            # Llamada de red bloqueante: en un hilo para no congelar la interfaz
            new_title = await asyncio.to_thread(ask_assistant, prompt, contexto)
        except Exception as ex:
            new_title = f"Error: {ex}"

        new_title = (new_title or "").strip().replace('"', '')
        if not new_title or new_title.startswith(("Error", "Conecta", "Falta", "🧘")):
            show_snack(self._pg, ft.SnackBar(content=ft.Text(f"❌ La IA no pudo mejorar el título. {new_title}"[:200]), bgcolor=self.theme["error"]))
            return
        self.nueva_tarea_input.value = new_title
        self._pg.update()
    
    def toggle_tarea(self, tarea):
        tarea.completada = not tarea.completada
        self.db.commit()
        self.cargar_tareas()
        self._pg.update()
    
    def eliminar_tarea(self, tarea):
        self.db.delete(tarea)
        self.db.commit()
        self.cargar_tareas()
        self._pg.update()
