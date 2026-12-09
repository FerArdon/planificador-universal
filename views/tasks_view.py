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
        
        input_row = ft.Row([self.nueva_tarea_input, magic_btn, add_button], spacing=10)
        
        # Lista de tareas
        self.tareas_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)
        self.cargar_tareas()
        
        # Contenido
        self.content = ft.Column([
            header,
            ft.Container(height=20),
            input_row,
            ft.Container(height=20),
            self.tareas_list,
        ], scroll=ft.ScrollMode.AUTO, spacing=0)
    
    def cargar_tareas(self):
        from database import Tarea
        self.tareas_list.controls.clear()
        
        tareas = self.db.query(Tarea).filter(Tarea.user_id == self.user.id).all()
        
        if not tareas:
            self.tareas_list.controls.append(
                ft.Text("No hay tareas. ¡Agrega una para empezar!", color=self.theme["text_secondary"], italic=True)
            )
        else:
            for tarea in tareas:
                self.tareas_list.controls.append(self._crear_tarea_card(tarea))
    
    def _crear_tarea_card(self, tarea):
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
                    ft.Text(
                        tarea.etiqueta or "Sin etiqueta",
                        color=self.theme["accent"],
                        size=12
                    ) if tarea.etiqueta else ft.Container(),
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
            nueva = Tarea(
                titulo=self.nueva_tarea_input.value.strip(),
                user_id=self.user.id
            )
            self.db.add(nueva)
            self.db.commit()
            self.nueva_tarea_input.value = ""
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
