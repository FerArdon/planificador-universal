import flet as ft
import os

class PrintableView(ft.Column):
    def __init__(self, page, theme, on_navigate, on_back):
        super().__init__()
        self.main_page = page
        self.theme = theme
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.expand = True
        self.scroll = ft.ScrollMode.AUTO

        # Header
        header = ft.Row(
            controls=[
                ft.Row([
                    ft.IconButton(
                        ft.icons.ARROW_BACK_IOS_NEW_ROUNDED, 
                        icon_color=self.theme.accent, 
                        tooltip="Regresar",
                        on_click=self.on_back
                    ),
                    ft.Text("Recursos Imprimibles", font_family="Playfair", size=40, color=self.theme.text_primary, weight=ft.FontWeight.BOLD),
                ], spacing=10),
                ft.Icon(ft.icons.PRINT_ROUNDED, color=self.theme.accent, size=30)
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        # Resource Cards
        resources = [
            {
                "title": "Planificador Diario del Éxito",
                "desc": "Formato A4. Incluye objetivos, horario, gratitud y notas.",
                "icon": ft.icons.TODAY,
                "file_name": "planificador_diario.html"
            },
            {
                "title": "Calendario Mensual",
                "desc": "Vista mensual limpia para organizar eventos clave.",
                "icon": "calendar_today",
                "file_name": "calendario_mensual.html"
            },
             {
                "title": "Rastreador de Hábitos",
                "desc": "Matriz mensual para seguimiento de nuevos hábitos.",
                "icon": ft.icons.TRACK_CHANGES,
                "file_name": "habit_tracker.html"
            },
            {
                "title": "Pack de Stickers +500",
                "desc": "Etiquetas y frases motivacionales. (Archivo PNG)",
                "icon": ft.icons.STAR,
                "file_name": "stickers.png",
                "type": "image"
            }
        ]

        grid = ft.Row(spacing=20, wrap=True)
        for res in resources:
            grid.controls.append(self._build_resource_card(res))

        content_card = ft.Container(
            content=grid,
            bgcolor="#CCFFFFFF",
            border=ft.border.all(1, "#FFFFFF"),
            border_radius=20,
            padding=30,
            shadow=ft.BoxShadow(blur_radius=20, color="#0D000000", offset=ft.Offset(0, 5))
        )

        self.controls = [
            header,
            ft.Divider(height=20, color="transparent"),
            content_card
        ]

    def _build_resource_card(self, res):
        return ft.Container(
            content=ft.Column([
                ft.Icon(res["icon"], size=40, color=self.theme.accent),
                ft.Text(res["title"], size=18, weight="bold", color=self.theme.text_primary),
                ft.Text(res["desc"], size=13, color=self.theme.text_secondary, text_align=ft.TextAlign.CENTER),
                ft.Button(
                    "Descargar / Imprimir",
                    icon=ft.icons.DOWNLOAD,
                    style=ft.ButtonStyle(
                        color="white",
                        bgcolor=self.theme.accent,
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=lambda e: self._generate_and_open_html(res["file_name"], res["title"], res.get("type", "html"))
                )
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
            bgcolor="white",
            padding=30,
            border_radius=15,
            width=250,
            height=300,
            alignment=ft.Alignment(0, 0),
            shadow=ft.BoxShadow(blur_radius=10, color="rgba(0,0,0,0.05)", offset=ft.Offset(0, 5))
        )

    def _generate_and_open_html(self, filename, title, file_type="html"):
        filepath = os.path.abspath(f"assets/{filename}")
        
        if file_type == "image":
             # Just open the image if it exists
             if os.path.exists(filepath):
                 os.startfile(filepath)
             else:
                 print(f"File not found: {filepath}")
             return

        # Generate a beautiful HTML for printing
        html_content = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <title>{title}</title>
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;500&display=swap');
                body {{ font-family: 'Inter', sans-serif; padding: 40px; color: #333; }}
                h1 {{ font-family: 'Playfair Display', serif; color: #BFA181; text-align: center; border-bottom: 2px solid #F0F0F0; padding-bottom: 20px; }}
                .container {{ max-width: 800px; margin: 0 auto; border: 1px solid #ddd; padding: 30px; border-radius: 10px; }}
                .section {{ margin-bottom: 30px; }}
                .section-title {{ font-weight: bold; text-transform: uppercase; color: #666; margin-bottom: 10px; font-size: 0.9em; letter-spacing: 1px; }}
                .box {{ border: 1px solid #eee; background: #fafafa; height: 100px; border-radius: 5px; }}
                .lines {{ border-bottom: 1px solid #eee; height: 30px; }}
                .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
                @media print {{ body {{ padding: 0; }} .container {{ border: none; }} }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>{title}</h1>
                <div class="grid">
                    <div class="section">
                        <div class="section-title">Enfoque Principal</div>
                        <div class="box"></div>
                    </div>
                    <div class="section">
                        <div class="section-title">Afirmación del Día</div>
                        <div class="box"></div>
                    </div>
                </div>
                
                <div class="section">
                    <div class="section-title">Horario</div>
                    <div class="lines"></div>
                    <div class="lines"></div>
                    <div class="lines"></div>
                    <div class="lines"></div>
                    <div class="lines"></div>
                    <div class="lines"></div>
                    <div class="lines"></div>
                    <div class="lines"></div>
                </div>

                <div class="grid">
                    <div class="section">
                        <div class="section-title">Prioridades</div>
                        <div class="lines"></div>
                        <div class="lines"></div>
                        <div class="lines"></div>
                    </div>
                    <div class="section">
                        <div class="section-title">Notas</div>
                         <div class="box" style="height: 100px"></div>
                    </div>
                </div>
            </div>
            <script>window.print();</script>
        </body>
        </html>
        """
        
        # Save file
        os.makedirs("assets", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # Open in default browser
        os.startfile(filepath)
