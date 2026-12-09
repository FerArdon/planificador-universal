import flet as ft
import bcrypt
from database import User, get_session


class PasswordRecoveryView(ft.Container):
    """Recuperación de contraseña sin servidor: usuario → pregunta de seguridad
    guardada al registrarse → respuesta → nueva contraseña."""

    def __init__(self, page, theme, on_go_to_login):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.on_go_to_login = on_go_to_login

        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.alignment = ft.Alignment(0, 0)

        self._user = None
        self.step = "username"

        self.username_input = ft.TextField(
            label="Usuario",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300,
            on_submit=self._handle_username,
        )

        self.question_text = ft.Text("", color=theme["text_primary"], size=15, weight="bold")

        self.answer_input = ft.TextField(
            label="Tu respuesta",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300,
            on_submit=self._handle_answer,
        )

        self.new_password_input = ft.TextField(
            label="Nueva contraseña",
            password=True,
            can_reveal_password=True,
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300,
        )

        self.confirm_password_input = ft.TextField(
            label="Confirma la nueva contraseña",
            password=True,
            can_reveal_password=True,
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300,
            on_submit=self._handle_new_password,
        )

        self.error_text = ft.Text("", color=theme["error"], size=12)
        self.success_text = ft.Text("", color="#4CAF50", size=12)

        self.title_text = ft.Text("Recuperar contraseña", size=26, weight="bold", color=theme["text_primary"])
        self.subtitle_text = ft.Text(
            "Escribe tu usuario para continuar", color=theme["text_secondary"]
        )

        self.step_content = ft.Column(spacing=10)

        self.action_btn = ft.Button(
            "Continuar",
            color="black",
            bgcolor=theme["primary"],
            width=300,
            height=50,
            on_click=self._handle_username,
        )

        self.content = ft.Container(
            content=ft.Column([
                ft.Image(src="logo.png", width=75, height=75, fit=ft.BoxFit.CONTAIN),
                self.title_text,
                self.subtitle_text,
                ft.Container(height=20),
                self.step_content,
                self.error_text,
                self.success_text,
                ft.Container(height=10),
                self.action_btn,
                ft.Row([
                    ft.TextButton("Volver a Iniciar Sesión", on_click=lambda _: self.on_go_to_login())
                ], alignment=ft.MainAxisAlignment.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            padding=40,
            bgcolor=theme["bg_medium"],
            border_radius=20,
            width=400,
            shadow=ft.BoxShadow(blur_radius=20, color="black"),
        )

        self._render_step()

    def _render_step(self):
        self.error_text.value = ""
        self.success_text.value = ""
        if self.step == "username":
            self.subtitle_text.value = "Escribe tu usuario para continuar"
            self.step_content.controls = [self.username_input]
            self.action_btn.text = "Continuar"
            self.action_btn.on_click = self._handle_username
        elif self.step == "answer":
            self.subtitle_text.value = "Responde tu pregunta de seguridad"
            self.step_content.controls = [self.question_text, self.answer_input]
            self.action_btn.text = "Verificar respuesta"
            self.action_btn.on_click = self._handle_answer
        elif self.step == "newpass":
            self.subtitle_text.value = "Elige tu nueva contraseña"
            self.step_content.controls = [self.new_password_input, self.confirm_password_input]
            self.action_btn.text = "Guardar nueva contraseña"
            self.action_btn.on_click = self._handle_new_password
        try:
            if self.page:
                self.update()
        except RuntimeError:
            pass

    def _handle_username(self, e):
        username = self.username_input.value.strip()
        if not username:
            self.error_text.value = "Escribe tu usuario."
            self.update()
            return

        db = get_session()
        user = db.query(User).filter(User.username == username).first()
        db.close()

        if not user:
            self.error_text.value = "No existe ningún usuario con ese nombre."
            self.update()
            return

        if not user.security_question or not user.security_answer_hash:
            self.error_text.value = (
                "Esta cuenta no tiene una pregunta de seguridad configurada todavía. "
                "Pide ayuda al desarrollador para recuperarla."
            )
            self.update()
            return

        self._user = user
        self.question_text.value = user.security_question
        self.step = "answer"
        self._render_step()

    def _handle_answer(self, e):
        respuesta = (self.answer_input.value or "").strip().lower()
        if not respuesta:
            self.error_text.value = "Escribe tu respuesta."
            self.update()
            return

        if not bcrypt.checkpw(respuesta.encode("utf-8"), self._user.security_answer_hash.encode("utf-8")):
            self.error_text.value = "Respuesta incorrecta. Intenta de nuevo."
            self.update()
            return

        self.step = "newpass"
        self._render_step()

    def _handle_new_password(self, e):
        nueva = self.new_password_input.value or ""
        confirmar = self.confirm_password_input.value or ""

        if len(nueva) < 4:
            self.error_text.value = "La contraseña debe tener al menos 4 caracteres."
            self.update()
            return

        if nueva != confirmar:
            self.error_text.value = "Las contraseñas no coinciden."
            self.update()
            return

        db = get_session()
        user = db.query(User).filter(User.id == self._user.id).first()
        user.password_hash = bcrypt.hashpw(nueva.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        db.commit()
        db.close()

        self.success_text.value = "¡Contraseña actualizada! Ya puedes iniciar sesión."
        self.step_content.controls = []
        self.action_btn.text = "Ir a Iniciar Sesión"
        self.action_btn.on_click = lambda e: self.on_go_to_login()
        self.update()
