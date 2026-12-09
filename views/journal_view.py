import flet as ft
from datetime import datetime
from utils.snack import show_snack

class JournalView(ft.Container):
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
            ft.Text("Diario Personal", size=28, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
        ], spacing=10)
        
        # Input para nueva entrada
        self.entrada_input = ft.TextField(
            hint_text="¿Cómo te sientes hoy? Escribe tus pensamientos...",
            border_color=theme["accent"],
            color=theme["text_primary"],
            multiline=True,
            min_lines=8,
            max_lines=16,
            expand=True,  # ocupa todo el ancho de la fila
        )
        
        save_button = ft.Button(
            "Guardar Entrada",
            icon=ft.icons.SAVE,
            bgcolor=theme["primary"],
            color="#000000",
            on_click=self.guardar_entrada
        )
        
        ai_button = ft.OutlinedButton(
            "💡 Ayúdame a escribir",
            icon=ft.icons.STARS,
            on_click=self.sugerir_diario,
            style=ft.ButtonStyle(color=theme["primary"])
        )
        
        button_row = ft.Row([save_button, ai_button], spacing=10)
        
        # Lista de entradas
        self.entradas_list = ft.Column(spacing=15, scroll=ft.ScrollMode.AUTO)
        self.cargar_entradas()
        
        # Contenido
        self.content = ft.Column([
            header,
            ft.Container(height=20),
            ft.Text("Nueva Entrada", size=18, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
            ft.Container(height=10),
            ft.Row([self.entrada_input]),
            ft.Container(height=10),
            button_row,
            ft.Container(height=30),
            ft.Divider(color=theme["bg_medium"]),
            ft.Container(height=20),
            ft.Text("Entradas Anteriores", size=18, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
            ft.Container(height=10),
            self.entradas_list,
        ], scroll=ft.ScrollMode.AUTO, spacing=0)
    
    def cargar_entradas(self):
        from database import Diario
        self.entradas_list.controls.clear()
        
        entradas = self.db.query(Diario).filter(Diario.user_id == self.user.id).order_by(Diario.fecha.desc()).limit(10).all()
        
        if not entradas:
            self.entradas_list.controls.append(
                ft.Text("No hay entradas aún. ¡Escribe tu primera entrada!", color=self.theme["text_secondary"], italic=True)
            )
        else:
            for entrada in entradas:
                self.entradas_list.controls.append(self._crear_entrada_card(entrada))
    
    def _crear_entrada_card(self, entrada):
        fecha_str = entrada.fecha.strftime("%d/%m/%Y %H:%M")

        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.icons.BOOK, color=self.theme["primary"], size=20),
                    ft.Text(fecha_str, color=self.theme["accent"], size=12),
                    ft.Container(expand=True),
                    ft.IconButton(
                        icon=ft.icons.VISIBILITY_OUTLINED,
                        icon_color=self.theme["accent"],
                        tooltip="Ver completo",
                        on_click=lambda e, t=entrada: self._ver_entrada(t)
                    ),
                    ft.IconButton(
                        icon=ft.icons.EDIT_OUTLINED,
                        icon_color=self.theme["info"],
                        tooltip="Editar entrada",
                        on_click=lambda e, t=entrada: self._editar_entrada(t)
                    ),
                    ft.IconButton(
                        icon=ft.icons.DELETE_OUTLINE,
                        icon_color=self.theme["error"],
                        tooltip="Eliminar entrada",
                        on_click=lambda e, t=entrada: self.eliminar_entrada(t)
                    ),
                ], spacing=5),
                ft.Container(height=8),
                ft.Text(
                    entrada.contenido[:300] + ("..." if len(entrada.contenido) > 300 else ""),
                    color=self.theme["text_secondary"],
                    size=14,
                ),
            ]),
            bgcolor=self.theme["bg_medium"],
            padding=20,
            border_radius=8,
        )

    def _ver_entrada(self, entrada):
        self._current_dialog = ft.AlertDialog(
            title=ft.Text(
                entrada.fecha.strftime("%A, %d de %B de %Y — %H:%M"),
                weight="bold",
                color=self.theme["accent"],
            ),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(
                        entrada.contenido,
                        color=self.theme["text_primary"],
                        size=15,
                        selectable=True,
                    ),
                ], scroll=ft.ScrollMode.AUTO),
                width=520,
                height=400,
            ),
            actions=[
                ft.TextButton("Cerrar", on_click=lambda _: self._close_dialog()),
                ft.ElevatedButton(
                    "Editar",
                    icon=ft.icons.EDIT_OUTLINED,
                    bgcolor=self.theme["info"],
                    color="white",
                    on_click=lambda _: (self._close_dialog(), self._editar_entrada(entrada)),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._current_dialog.open = True
        self._pg.overlay.append(self._current_dialog)
        self._pg.update()

    def _editar_entrada(self, entrada):
        texto_field = ft.TextField(
            value=entrada.contenido,
            multiline=True,
            min_lines=6,
            max_lines=14,
            border_color=self.theme["accent"],
            color=self.theme["text_primary"],
            autofocus=True,
        )

        def _guardar(e):
            nuevo_texto = texto_field.value.strip()
            if not nuevo_texto:
                texto_field.error_text = "El contenido no puede estar vacío"
                texto_field.update()
                return
            entrada.contenido = nuevo_texto
            self.db.commit()
            self._close_dialog()
            self.cargar_entradas()
            self._pg.update()
            show_snack(self._pg, ft.SnackBar(
                content=ft.Text("✅ Entrada actualizada"),
                bgcolor=self.theme["success"],
            ))

        self._current_dialog = ft.AlertDialog(
            title=ft.Text(
                f"Editar entrada — {entrada.fecha.strftime('%d/%m/%Y %H:%M')}",
                weight="bold",
            ),
            content=ft.Container(
                content=texto_field,
                width=500,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.ElevatedButton(
                    "Guardar cambios",
                    bgcolor=self.theme["primary"],
                    color="black",
                    on_click=_guardar,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._current_dialog.open = True
        self._pg.overlay.append(self._current_dialog)
        self._pg.update()

    def _close_dialog(self):
        if hasattr(self, "_current_dialog") and self._current_dialog:
            self._current_dialog.open = False
            self._pg.update()
    
    def guardar_entrada(self, e):
        if self.entrada_input.value.strip():
            from database import Diario
            nueva = Diario(
                contenido=self.entrada_input.value.strip(),
                user_id=self.user.id
            )
            self.db.add(nueva)
            self.db.commit()
            self.entrada_input.value = ""
            self.cargar_entradas()
            self._pg.update()
            
            # Mostrar mensaje de éxito
            show_snack(self._pg, ft.SnackBar(content=ft.Text("✅ Entrada guardada exitosamente"), bgcolor=self.theme["success"]))
            self._pg.update()

    def sugerir_diario(self, e):
        current_text = self.entrada_input.value.strip()
        if not current_text:
            prompt = "Dame una idea para empezar a escribir en mi diario hoy sobre productividad o bienestar."
        else:
            prompt = f"Continúa esta entrada de diario para FER, manteniendo el tono personal y reflexivo: '{current_text}'"
        
        show_snack(self._pg, ft.SnackBar(content=ft.Text("✨ Gemini está pensando...")))
        from ai_core import ask_assistant
        suggestion = ask_assistant(prompt, "CONTEXTO: Estás ayudando a FER a escribir en su diario personal.")
        self.entrada_input.value += ("\n\n💡 IA Sugiere: " + suggestion)
        self._pg.update()

    def eliminar_entrada(self, entrada):
        self.db.delete(entrada)
        self.db.commit()
        self.cargar_entradas()
        self._pg.update()
