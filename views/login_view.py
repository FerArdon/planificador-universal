import flet as ft
import bcrypt
from database import User, get_session

class LoginView(ft.Container):
    def __init__(self, page, theme, on_login_success, on_go_to_register, on_go_to_recover=None):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.on_login_success = on_login_success
        self.on_go_to_register = on_go_to_register
        self.on_go_to_recover = on_go_to_recover
        
        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.alignment = ft.Alignment(0, 0)
        
        self.username_input = ft.TextField(
            label="Usuario",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300,
            on_submit=self.handle_login
        )
        
        self.password_input = ft.TextField(
            label="Contraseña",
            password=True,
            can_reveal_password=True,
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300,
            on_submit=self.handle_login
        )
        
        self.error_text = ft.Text("", color=theme["error"], size=12)
        
        self.content = ft.Container(
            content=ft.Column([
                ft.Image(src="logo.png", width=80, height=80, fit=ft.BoxFit.CONTAIN),
                ft.Text("Bienvenido de nuevo", size=28, weight="bold", color=theme["text_primary"]),
                ft.Text("Ingresa tus credenciales para continuar", color=theme["text_secondary"]),
                ft.Container(height=20),
                self.username_input,
                self.password_input,
                ft.Row([
                    ft.TextButton(
                        "¿Olvidaste tu contraseña?",
                        on_click=lambda _: self.on_go_to_recover() if self.on_go_to_recover else None,
                    )
                ], alignment=ft.MainAxisAlignment.END, width=300),
                self.error_text,
                ft.Container(height=10),
                ft.Button(
                    "Iniciar Sesión",
                    color="black",
                    bgcolor=theme["primary"],
                    width=300,
                    height=50,
                    on_click=self.handle_login
                ),
                ft.Row([
                    ft.Text("¿No tienes cuenta?", color=theme["text_secondary"]),
                    ft.TextButton("Regístrate", on_click=lambda _: self.on_go_to_register())
                ], alignment=ft.MainAxisAlignment.CENTER)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            padding=40,
            bgcolor=theme["bg_medium"],
            border_radius=20,
            width=400,
            shadow=ft.BoxShadow(blur_radius=20, color="black")
        )

    def handle_login(self, e):
        username = self.username_input.value.strip()
        password = self.password_input.value
        
        if not username or not password:
            self.error_text.value = "Por favor completa todos los campos"
            self.update()
            return
        
        db = get_session()
        user = db.query(User).filter(User.username == username).first()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            self.on_login_success(user)
        else:
            self.error_text.value = "Usuario o contraseña incorrectos"
            self.update()
        db.close()
