import flet as ft
from datetime import datetime
from database import Nota

class NotebookView(ft.Container):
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
            ft.Text("Cuaderno de Notas", size=28, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
        ], spacing=10)
        
        # Área de notas rápidas
        self.nota_input = ft.TextField(
            hint_text="Escribe una nota rápida...",
            border_color=theme["accent"],
            color=theme["text_primary"],
            multiline=True,
            min_lines=3,
            max_lines=5,
            expand=True,
        )
        
        save_button = ft.Button(
            "Guardar Nota",
            icon=ft.icons.SAVE,
            bgcolor=theme["primary"],
            color="#000000",
            on_click=self.guardar_nota
        )
        
        self.notas_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)
        self.cargar_notas()
        
        # Contenido
        self.content = ft.Column([
            header,
            ft.Container(height=20),
            ft.Row([self.nota_input]),
            ft.Container(height=10),
            save_button,
            ft.Container(height=20),
            ft.Divider(color=theme["bg_medium"]),
            ft.Container(height=10),
            ft.Text("Tus Notas", size=18, weight="bold", color=theme["text_primary"]),
            ft.Container(expand=True, content=self.notas_list)
        ], scroll=ft.ScrollMode.AUTO, spacing=0)
    
    def cargar_notas(self):
        self.notas_list.controls.clear()
        notas = self.db.query(Nota).filter(Nota.user_id == self.user.id).order_by(Nota.fecha_creacion.desc()).all()
        
        if not notas:
            self.notas_list.controls.append(
                ft.Container(
                    content=ft.Text("No tienes notas aún.", color=self.theme["text_secondary"], italic=True),
                    alignment=ft.Alignment(0, 0),
                    padding=20
                )
            )
        else:
            for nota in notas:
                self.notas_list.controls.append(self._crear_nota_card(nota))

    def _crear_nota_card(self, nota):
        return ft.Container(
            content=ft.Row([
                ft.Icon(ft.icons.STICKY_NOTE_2_OUTLINED, color=self.theme["primary"]),
                ft.Text(nota.contenido, color=self.theme["text_primary"], expand=True, size=14),
                ft.IconButton(
                    icon=ft.icons.DELETE_OUTLINE,
                    icon_color=self.theme["error"],
                    on_click=lambda e, n=nota: self.eliminar_nota(n)
                )
            ], alignment="start"),
            bgcolor=self.theme["bg_medium"],
            padding=15,
            border_radius=8
        )

    def guardar_nota(self, e):
        if self.nota_input.value.strip():
            nueva = Nota(
                contenido=self.nota_input.value.strip(),
                user_id=self.user.id
            )
            self.db.add(nueva)
            self.db.commit()
            
            self.nota_input.value = ""
            self.cargar_notas()
            
            self._pg.show_dialog(ft.SnackBar(content=ft.Text("✅ Nota guardada"), bgcolor=self.theme["success"]))

    def eliminar_nota(self, nota):
        self.db.delete(nota)
        self.db.commit()
        self.cargar_notas()
        self._pg.update()
