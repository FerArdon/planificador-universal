import flet as ft

class CommandPalette(ft.Container):
    def __init__(self, page, theme, on_execute):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.on_execute = on_execute
        
        self.visible = False
        self.bgcolor = "rgba(0,0,0,0.8)"
        self.padding = 20
        self.expand = True
        self.alignment = ft.Alignment(0, -1)
        
        self._build()

    def _build(self):
        self.search_field = ft.TextField(
            hint_text="Escribe un comando... (ej: /nav dashboard, /tema neon, /tarea Nueva)",
            autofocus=True,
            on_submit=self._handle_submit,
            border_radius=10,
            bgcolor=self.theme["bg_medium"],
            color=self.theme["text_primary"],
            prefix_icon=ft.icons.TERMINAL
        )
        
        self.commands_list = ft.Column([
            ft.Text("Comandos Rápidos:", size=12, color=self.theme["text_secondary"]),
            self._cmd_item("Ir a Dashboard", "Ctrl+D", "/nav dashboard"),
            self._cmd_item("Nueva Tarea", "Ctrl+N", "/tarea "),
            self._cmd_item("Cambiar Tema", "T", "/tema "),
            self._cmd_item("Generar Reporte PDF", "P", "/export pdf"),
        ], spacing=5)

        self.content = ft.Container(
            content=ft.Column([
                self.search_field,
                ft.Divider(color=self.theme["bg_light"]),
                self.commands_list
            ], spacing=10, tight=True),
            width=500,
            bgcolor=self.theme["bg_dark"],
            padding=20,
            border_radius=15,
            border=ft.border.all(1, self.theme["primary"]),
            offset=ft.Offset(0, 0.1) # Aparece un poco abajo del tope
        )

    def _cmd_item(self, text, shortcut, cmd):
        return ft.ListTile(
            title=ft.Text(text, size=14),
            subtitle=ft.Text(cmd, size=11, color=self.theme["text_secondary"]),
            trailing=ft.Text(shortcut, size=10, weight="bold"),
            on_click=lambda _: self._execute(cmd)
        )

    def _execute(self, cmd):
        self.visible = False
        self.on_execute(cmd)
        self._pg.update()

    def _handle_submit(self, e):
        self._execute(self.search_field.value)
        self.search_field.value = ""

    def show(self):
        self.visible = True
        self.search_field.focus()
        self._pg.update()
