import flet as ft
import license_manager


class ActivationView(ft.Container):
    def __init__(self, page, theme, on_activated):
        super().__init__()
        self.pg = page
        self.theme = theme
        self.on_activated = on_activated

        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.alignment = ft.Alignment(0, 0)

        self.key_input = ft.TextField(
            label="Clave de licencia",
            hint_text="PLANI-XXXXXX-XXXXXX-XXXXXX-XXXXXX",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=380,
            text_align=ft.TextAlign.CENTER,
            on_submit=self._handle_activate,
        )

        self.status_text = ft.Text("", size=13)

        self.activate_btn = ft.Button(
            "Activar",
            color="black",
            bgcolor=theme["primary"],
            width=380,
            height=50,
            on_click=self._handle_activate,
        )

        self.content = ft.Container(
            content=ft.Column(
                [
                    ft.Image(
                        src="logo.png",
                        width=180,
                        height=180,
                        fit=ft.BoxFit.CONTAIN,
                        gapless_playback=True,
                    ),
                    ft.Text(
                        "Praxis",
                        size=26,
                        weight="bold",
                        color=theme["text_primary"],
                    ),
                    ft.Text(
                        "De la intención a la acción.",
                        size=13,
                        italic=True,
                        color=theme["text_secondary"],
                    ),
                    ft.Container(height=8),
                    ft.Text(
                        "Ingresa tu clave de licencia para continuar",
                        size=14,
                        color=theme["text_secondary"],
                    ),
                    ft.Container(height=16),
                    self.key_input,
                    self.status_text,
                    ft.Container(height=8),
                    self.activate_btn,
                    ft.Container(height=12),
                    ft.Text(
                        "¿No tienes una clave? Contacta al proveedor.",
                        size=12,
                        color=theme["text_secondary"],
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            padding=40,
            bgcolor=theme["bg_medium"],
            border_radius=20,
            width=460,
            shadow=ft.BoxShadow(blur_radius=24, color="black"),
        )

    def _handle_activate(self, e):
        key = self.key_input.value.strip()

        if not key:
            self._set_status("Ingresa una clave de licencia.", error=True)
            return

        self.activate_btn.disabled = True
        self.activate_btn.text = "Verificando..."
        self.pg.update()

        ok, reason = license_manager.activate(key)
        if ok:
            self._set_status("¡Licencia activada correctamente!", error=False)
            self.pg.update()
            import time
            time.sleep(0.8)
            self.on_activated()
        else:
            self.activate_btn.disabled = False
            self.activate_btn.text = "Activar"
            mensajes = {
                "invalid_key": "Clave inválida. Verifica e intenta de nuevo.",
                "no_internet": "No se pudo conectar al servidor de licencias. Revisa tu conexión a internet e intenta de nuevo.",
                "not_found": "Esta clave no está registrada. Contacta al proveedor.",
                "device_limit_reached": "Esta licencia ya alcanzó el máximo de equipos permitidos. Contacta al proveedor.",
            }
            self._set_status(mensajes.get(reason, "No se pudo activar la licencia."), error=True)
            self.pg.update()

    def _set_status(self, msg: str, error: bool):
        self.status_text.value = msg
        self.status_text.color = self.theme.get("error", "#FF5555") if error else "#4CAF50"
