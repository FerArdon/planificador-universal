import flet as ft
import bcrypt
from database import User, get_session

PREGUNTAS_SEGURIDAD = [
    "¿Cuál es el nombre de tu primera mascota?",
    "¿En qué ciudad naciste?",
    "¿Cuál es el nombre de tu mejor amigo de la infancia?",
    "¿Cuál es tu comida favorita?",
    "¿Cuál era el nombre de tu escuela primaria?",
]


class RegisterView(ft.Container):
    def __init__(self, page, theme, on_register_success, on_go_to_login):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.on_register_success = on_register_success
        self.on_go_to_login = on_go_to_login
        
        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.alignment = ft.Alignment(0, 0)
        
        self.username_input = ft.TextField(
            label="Usuario",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300
        )
        
        self.fullname_input = ft.TextField(
            label="Nombre Completo",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300
        )
        
        self.password_input = ft.TextField(
            label="Contraseña",
            password=True,
            can_reveal_password=True,
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300
        )
        
        self.security_question_dropdown = ft.Dropdown(
            label="Pregunta de seguridad",
            hint_text="Para recuperar tu contraseña si la olvidas",
            options=[ft.dropdown.Option(p) for p in PREGUNTAS_SEGURIDAD],
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300,
        )

        self.security_answer_input = ft.TextField(
            label="Respuesta",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=300
        )

        self.error_text = ft.Text("", color=theme["error"], size=12)

        self.content = ft.Container(
            content=ft.Column([
                ft.Image(src="logo.png", width=75, height=75, fit=ft.BoxFit.CONTAIN),
                ft.Text("Crea tu cuenta", size=28, weight="bold", color=theme["text_primary"]),
                ft.Text("Únete al planificador universal", color=theme["text_secondary"]),
                ft.Container(height=20),
                self.username_input,
                self.fullname_input,
                self.password_input,
                self.security_question_dropdown,
                self.security_answer_input,
                self.error_text,
                ft.Container(height=10),
                ft.Button(
                    "Registrarse",
                    color="black",
                    bgcolor=theme["primary"],
                    width=300,
                    height=50,
                    on_click=self.handle_register
                ),
                ft.Row([
                    ft.Text("¿Ya tienes cuenta?", color=theme["text_secondary"]),
                    ft.TextButton("Inicia Sesión", on_click=lambda _: self.on_go_to_login())
                ], alignment=ft.MainAxisAlignment.CENTER)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            padding=40,
            bgcolor=theme["bg_medium"],
            border_radius=20,
            width=400,
            shadow=ft.BoxShadow(blur_radius=20, color="black")
        )

    def handle_register(self, e):
        username = self.username_input.value.strip()
        fullname = self.fullname_input.value.strip()
        password = self.password_input.value
        pregunta = self.security_question_dropdown.value
        respuesta = (self.security_answer_input.value or "").strip()

        if not username or not password or not fullname:
            self.error_text.value = "Todos los campos son obligatorios"
            self.update()
            return

        if not pregunta or not respuesta:
            self.error_text.value = "Elige una pregunta de seguridad y escribe tu respuesta (sirve para recuperar tu contraseña)"
            self.update()
            return

        db = get_session()
        existing_user = db.query(User).filter(User.username == username).first()
        if existing_user:
            self.error_text.value = "El usuario ya existe"
            self.update()
            db.close()
            return

        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        # La respuesta se normaliza (minúsculas, sin espacios extra) para no ser
        # estricta con mayúsculas/acentos al momento de recuperarla.
        hashed_answer = bcrypt.hashpw(respuesta.lower().encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        new_user = User(
            username=username,
            full_name=fullname,
            password_hash=hashed_pw,
            security_question=pregunta,
            security_answer_hash=hashed_answer,
        )
        
        try:
            db.add(new_user)
            db.commit()
            self.on_register_success(new_user)
        except Exception as ex:
            self.error_text.value = f"Error al registrar: {str(ex)}"
            self.update()
        finally:
            db.close()
