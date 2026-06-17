import flet as ft
from database import User, get_session
from ai_core import set_api_key, find_best_model, validate_api_key
import local_storage
from utils.snack import show_snack

class ProfileView(ft.Container):
    def __init__(self, page, theme, user, on_navigate, on_back, db, on_change_theme=None):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.user = user
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.db = db
        self.on_change_theme = on_change_theme
        
        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.db = get_session()
        
        # File Picker initialization
        # FIX Flet 0.84: FilePicker ya no acepta on_result en constructor, se asigna como atributo
        self.file_picker = ft.FilePicker()
        self.file_picker.on_result = self._on_file_picked
        # En Flet 0.23+ FilePicker debe ir en services, no en overlay
        if hasattr(self._pg, "services"):
            self._pg.services.append(self.file_picker)
        else:
            self._pg.overlay.append(self.file_picker)

        # Avatar Preview Container
        initial_content = ft.Text(user.username[0].upper(), size=40, weight="bold", color="black")
        if user.profile_pic:
            initial_content = ft.Image(src=user.profile_pic, fit=ft.ImageFit.COVER, width=120, height=120)
            
        self.avatar_container = ft.Container(
            content=initial_content,
            width=120,
            height=120,
            bgcolor=theme["primary"],
            border_radius=60,
            alignment=ft.Alignment(0, 0),
            border=ft.border.all(3, theme["accent"]), # Borde más elegante
            clip_behavior=ft.ClipBehavior.HARD_EDGE, # Recortar imagen en círculo
            shadow=ft.BoxShadow(blur_radius=15, color=theme["primary"])
        )
        self.padding = 30
        
        # Inputs
        self.fullname_input = ft.TextField(
            label="Nombre Completo",
            value=user.full_name,
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=400
        )
        
        self.profile_pic_input = ft.TextField(
            label="Ruta de Foto (Selecciona una imagen)",
            value=user.profile_pic or "",
            read_only=True,
            border_color=theme["accent"],
            color=theme["text_primary"],
            expand=True,
            icon=ft.icons.IMAGE
        )
        
        self.upload_btn = ft.Button(
            "Buscar...",
            icon=ft.icons.FOLDER_OPEN,
            bgcolor=self.theme["bg_light"],
            color=self.theme["text_primary"],
            on_click=lambda _: self.file_picker.pick_files(allow_multiple=False, allowed_extensions=["png", "jpg", "jpeg", "gif"])
        )

        api_instructions = ft.Column([
            ft.Text("¿Cómo obtener tu API Key?", weight="bold", color=theme["text_primary"], size=14),
            ft.Text("• Groq (Recomendado): Entra a console.groq.com/keys, crea una cuenta y genera tu llave (empieza con gsk_).", color=theme["text_secondary"], size=12),
            ft.Text("• Gemini: Entra a aistudio.google.com/app/apikey y genera una llave.", color=theme["text_secondary"], size=12)
        ], spacing=2)

        self.api_key_input = ft.TextField(
            label="Gemini o Groq API Key",
            value=local_storage.get("GEMINI_API_KEY") or "",
            password=True,
            can_reveal_password=True,
            border_color=theme["primary"],
            color=theme["text_primary"],
            width=400,
            helper=ft.Text("Pega aquí tu llave de Groq (gsk_...) o Gemini", color=theme["text_secondary"], size=12)
        )
        
        # Theme toggle (All 10+ themes)
        from theme import AppTheme
        theme_options = [ft.dropdown.Option(k, v["name"]) for k, v in AppTheme.THEMES.items()]
        
        self.theme_dropdown = ft.Dropdown(
            label="Tema de la Interfaz",
            options=theme_options,
            value=local_storage.get("user_theme") or "gold",
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=400,
        )
        
        self.test_result = ft.Text("", color=theme["text_secondary"], size=12)
        self.success_text = ft.Text("", color=theme["success"])

        # Layout
        self.content = ft.Column([
            ft.Row([
                ft.IconButton(ft.icons.ARROW_BACK, on_click=on_back, icon_color=theme["primary"]),
                ft.Text("Mi Perfil", size=28, weight="bold", color=theme["text_primary"]),
            ], spacing=10),
            ft.Container(height=20),
            ft.Container(
                content=self.avatar_container,
                alignment=ft.Alignment(0, 0),
                shape=ft.BoxShape.CIRCLE
            ),
            ft.Container(height=20),
            ft.Text("Información Personal", size=18, weight="bold", color=theme["text_primary"]),
            self.fullname_input,
            ft.Row([self.profile_pic_input, self.upload_btn], spacing=10),
            ft.Container(height=10),
            self.api_key_input,
            api_instructions,
            ft.Container(height=20),
            ft.Text("Preferencias", size=18, weight="bold", color=theme["text_primary"]),
            self.theme_dropdown,
            ft.Container(height=20),
            ft.Row([
                ft.Button(
                    "Guardar Cambios",
                    bgcolor=theme["primary"],
                    color="black",
                    height=50,
                    width=200,
                    on_click=self.save_profile
                ),
                ft.OutlinedButton(
                    "Probar Conexión AI",
                    on_click=self.test_connection,
                    style=ft.ButtonStyle(color=theme["primary"])
                ),
            ], spacing=20),
            ft.Container(height=30),
            ft.Text("Mantenimiento y Datos", size=18, weight="bold", color=theme["text_primary"]),
            ft.Row([
                ft.Button("Exportar Excel", icon=ft.icons.TABLE_VIEW, on_click=lambda _: self._export("excel")),
                ft.Button("Exportar PDF", icon=ft.icons.PICTURE_AS_PDF, on_click=lambda _: self._export("pdf")),
                ft.Button("Reporte Ejecutivo", icon="stars", bgcolor=self.theme["primary"], color="black", on_click=self._generate_exec_report),
            ], spacing=10),
            self.test_result,
            self.success_text
        ], expand=True, scroll=ft.ScrollMode.AUTO)

    def _export(self, fmt):
        from services.export_service import ExportService
        show_snack(self._pg, ft.SnackBar(content=ft.Text(f"Exportando a {fmt}...")))

    def _generate_exec_report(self, e):
        from services.export_service import ExportService
        from database import Tarea, Finanza, PomodoroSession
        
        # Gathering real data
        tasks_done = self.db.query(Tarea).filter(Tarea.user_id == self.user.id, Tarea.completada == True).count()
        total_pomo_mins = self.db.query(PomodoroSession).filter(PomodoroSession.user_id == self.user.id).count() * 25
        income = sum([f.monto for f in self.db.query(Finanza).filter(Finanza.user_id == self.user.id, Finanza.tipo == "Ingreso").all()])
        expenses = sum([f.monto for f in self.db.query(Finanza).filter(Finanza.user_id == self.user.id, Finanza.tipo == "Egreso").all()])
        
        stats = {
            "tasks_done": tasks_done,
            "pomo_hours": round(total_pomo_mins / 60, 1),
            "balance": round(income - expenses, 2),
            "recommendation": "Tu nivel de productividad es alto. Se recomienda delegar tareas administrativas para enfocarte en el crecimiento estrategico."
        }
        
        ExportService.generate_executive_report(self.user, stats)
        show_snack(self._pg, ft.SnackBar(content=ft.Text("✅ Reporte Ejecutivo generado en la carpeta del proyecto."), bgcolor=self.theme["success"]))

    
    def _on_file_picked(self, e):
        if e.files and len(e.files) > 0:
            file_path = e.files[0].path
            self.profile_pic_input.value = file_path
            
            # Actualizar avatar visualmente
            self.avatar_container.content = ft.Image(src=file_path, fit=ft.ImageFit.COVER, width=120, height=120)
            self.avatar_container.update()
            
            show_snack(self._pg, ft.SnackBar(content=ft.Text("✅ Imagen seleccionada"), bgcolor=self.theme["success"]))
            self._pg.update()

    def test_connection(self, e):
        self.test_result.value = "⏳ Probando conexión..."
        self.test_result.color = self.theme["text_secondary"]
        self.update()
        
        api_key = self.api_key_input.value.strip()
        if not api_key:
            self.test_result.value = "❌ Primero introduce una API Key"
            self.test_result.color = self.theme["error"]
            self.update()
            return

        try:
            success, msg = validate_api_key(api_key)
            if success:
                model = find_best_model()
                self.test_result.value = f"✅ ¡Conexión exitosa! Usando: {model}"
                self.test_result.color = self.theme["success"]
                set_api_key(api_key)
            else:
                self.test_result.value = f"❌ {msg}"
                self.test_result.color = self.theme["error"]
        except Exception as ex:
            self.test_result.value = f"❌ Error: {str(ex)}"
            self.test_result.color = self.theme["error"]
        self.update()

    def save_profile(self, e):
        try:
            # Re-fetch user to avoid session issues
            user_in_db = self.db.query(User).filter(User.id == self.user.id).first()
            user_in_db.full_name = self.fullname_input.value.strip()
            user_in_db.profile_pic = self.profile_pic_input.value.strip() or None
            self.db.commit()

            # Update local user object
            self.user.full_name = user_in_db.full_name
            self.user.profile_pic = user_in_db.profile_pic
            
            # Guardar API Key en almacenamiento local ANTES de reconstruir la UI
            api_key = self.api_key_input.value.strip()
            local_storage.set("GEMINI_API_KEY", api_key)
            set_api_key(api_key)
            
            self.success_text.value = "Perfil y API Key actualizados correctamente"
            
            # Solo actualizar el tema si realmente cambió (esto reconstruye la UI y lee de local_storage)
            current_theme = local_storage.get("user_theme") or "gold"
            if self.on_change_theme and self.theme_dropdown.value != current_theme:
                self.on_change_theme(self.theme_dropdown.value)
            else:
                try:
                    if self._pg:
                        self.update()
                except:
                    pass

        except Exception as ex:
            print(f"Error en save_profile: {ex}")
            try:
                self.success_text.value = f"Error: {str(ex)}"
                self.success_text.color = self.theme["error"]
                self.update()
            except:
                pass
