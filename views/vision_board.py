import flet as ft
from database import VisionItem
from utils.snack import show_snack

# Paleta de colores para las tarjetas
CARD_COLORS = {
    "Viajes":        "#1565C0",
    "Carrera":       "#6A1B9A",
    "Salud":         "#2E7D32",
    "Hogar":         "#E65100",
    "Creatividad":   "#880E4F",
    "Amor":          "#B71C1C",
    "Educación":     "#00695C",
    "Finanzas":      "#1B5E20",
    "General":       "#37474F",
}

CATEGORIAS = list(CARD_COLORS.keys())


class VisionBoardView(ft.Container):
    def __init__(self, page, theme, user, on_navigate, on_back, db):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.user = user
        self.on_navigate = on_navigate
        self.on_back = on_back
        self.db = db

        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30
        self.scroll = ft.ScrollMode.AUTO

        self._init_ui()

    # ─────────────────────────────────────────────────────────────────────────
    # UI principal
    # ─────────────────────────────────────────────────────────────────────────

    def _init_ui(self):
        header = ft.Row([
            ft.IconButton(
                ft.icons.ARROW_BACK,
                on_click=self.on_back,
                icon_color=self.theme["primary"]
            ),
            ft.Icon(ft.icons.AUTO_AWESOME, color=self.theme["accent"], size=28),
            ft.Text(
                "Tablero de Visión",
                size=28, weight="bold",
                color=self.theme["text_primary"]
            ),
            ft.Container(expand=True),
            ft.ElevatedButton(
                "Nueva Meta",
                icon=ft.icons.ADD,
                bgcolor=self.theme["primary"],
                color="black",
                on_click=self._open_add_dialog,
            ),
        ], spacing=12, vertical_alignment="center")

        self.grid_container = ft.Column(spacing=0)
        self._rebuild_grid()

        self.content = ft.Column([
            header,
            ft.Container(height=10),
            ft.Text(
                "Visualiza tus metas y sueños. Cada tarjeta es un recordatorio de hacia dónde vas.",
                size=13,
                color=self.theme["text_secondary"],
                italic=True,
            ),
            ft.Container(height=20),
            self.grid_container,
        ], expand=True)

    # ─────────────────────────────────────────────────────────────────────────
    # Grid de tarjetas
    # ─────────────────────────────────────────────────────────────────────────

    def _rebuild_grid(self):
        items = self.db.query(VisionItem).filter(
            VisionItem.user_id == self.user.id
        ).order_by(VisionItem.fecha_creacion.asc()).all()

        self.grid_container.controls.clear()

        if not items:
            self.grid_container.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.icons.AUTO_AWESOME_OUTLINED,
                                color=self.theme["text_secondary"], size=60),
                        ft.Text(
                            "Tu tablero está vacío.",
                            size=18, weight="bold",
                            color=self.theme["text_secondary"]
                        ),
                        ft.Text(
                            "Presiona «Nueva Meta» para agregar tu primer sueño.",
                            size=13,
                            color=self.theme["text_secondary"],
                            italic=True,
                        ),
                        ft.Container(height=10),
                        ft.ElevatedButton(
                            "Agregar mi primera meta",
                            icon=ft.icons.ADD,
                            bgcolor=self.theme["primary"],
                            color="black",
                            on_click=self._open_add_dialog,
                        ),
                    ], horizontal_alignment="center", spacing=12),
                    alignment=ft.Alignment(0, 0),
                    expand=True,
                    padding=60,
                )
            )
            return

        # Distribuir en 3 columnas (masonry style)
        cols = [ft.Column(spacing=15, expand=1) for _ in range(3)]
        for idx, item in enumerate(items):
            cols[idx % 3].controls.append(self._build_card(item))

        self.grid_container.controls.append(
            ft.Row(cols, spacing=15, vertical_alignment="start")
        )

    def _build_card(self, item: VisionItem):
        bg = CARD_COLORS.get(item.categoria, "#37474F")

        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Container(
                        content=ft.Text(
                            item.categoria,
                            size=10, weight="bold", color="white"
                        ),
                        bgcolor="rgba(255,255,255,0.2)",
                        padding=ft.padding.symmetric(horizontal=8, vertical=3),
                        border_radius=10,
                    ),
                    ft.Container(expand=True),
                    ft.IconButton(
                        ft.icons.DELETE_OUTLINE,
                        icon_color="rgba(255,255,255,0.6)",
                        icon_size=16,
                        tooltip="Eliminar",
                        on_click=lambda e, iid=item.id: self._delete_item(iid),
                    ),
                ], spacing=5),
                ft.Container(height=8),
                ft.Text(
                    item.titulo,
                    size=18, weight="bold", color="white",
                    overflow=ft.TextOverflow.ELLIPSIS,
                    max_lines=2,
                ),
                ft.Container(height=4),
                ft.Text(
                    item.descripcion or "",
                    size=12, color="rgba(255,255,255,0.8)",
                    italic=True,
                    overflow=ft.TextOverflow.ELLIPSIS,
                    max_lines=3,
                ),
            ], spacing=0),
            bgcolor=bg,
            border_radius=16,
            padding=20,
            shadow=ft.BoxShadow(
                blur_radius=15,
                color="rgba(0,0,0,0.3)",
                offset=ft.Offset(0, 5)
            ),
            on_click=lambda e, i=item: self._open_edit_dialog(i),
            ink=True,
        )

    # ─────────────────────────────────────────────────────────────────────────
    # Diálogo: Agregar
    # ─────────────────────────────────────────────────────────────────────────

    def _open_add_dialog(self, e=None):
        titulo_field = ft.TextField(
            label="Título de la meta",
            hint_text="Ej: Comprar mi casa",
            border_color=self.theme["primary"],
            autofocus=True,
        )
        desc_field = ft.TextField(
            label="Descripción (opcional)",
            hint_text="Ej: Una casa con jardín en las afueras...",
            border_color=self.theme["accent"],
            multiline=True,
            min_lines=2,
            max_lines=4,
        )
        cat_dd = ft.Dropdown(
            label="Categoría",
            options=[ft.dropdown.Option(c) for c in CATEGORIAS],
            value="General",
            border_color=self.theme["primary"],
        )

        def _save(e):
            titulo = (titulo_field.value or "").strip()
            if not titulo:
                titulo_field.error_text = "El título es obligatorio"
                titulo_field.update()
                return
            new_item = VisionItem(
                titulo=titulo,
                descripcion=(desc_field.value or "").strip(),
                categoria=cat_dd.value or "General",
                color=CARD_COLORS.get(cat_dd.value, "#37474F"),
                user_id=self.user.id,
            )
            self.db.add(new_item)
            self.db.commit()
            self._close_dialog()
            self._rebuild_grid()
            self.grid_container.update()
            show_snack(self._pg, ft.SnackBar(
                content=ft.Text(f"✨ Meta «{titulo}» agregada"),
                bgcolor=self.theme["success"],
            ))

        self._current_dialog = ft.AlertDialog(
            title=ft.Text("Nueva Meta", weight="bold"),
            content=ft.Container(
                content=ft.Column([
                    titulo_field,
                    ft.Container(height=8),
                    desc_field,
                    ft.Container(height=8),
                    cat_dd,
                ], tight=True),
                width=380,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.ElevatedButton(
                    "Guardar",
                    bgcolor=self.theme["primary"],
                    color="black",
                    on_click=_save,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._current_dialog.open = True
        self._pg.overlay.append(self._current_dialog)
        self._pg.update()

    # ─────────────────────────────────────────────────────────────────────────
    # Diálogo: Editar
    # ─────────────────────────────────────────────────────────────────────────

    def _open_edit_dialog(self, item: VisionItem):
        titulo_field = ft.TextField(
            label="Título de la meta",
            value=item.titulo,
            border_color=self.theme["primary"],
            autofocus=True,
        )
        desc_field = ft.TextField(
            label="Descripción",
            value=item.descripcion or "",
            border_color=self.theme["accent"],
            multiline=True,
            min_lines=2,
            max_lines=4,
        )
        cat_dd = ft.Dropdown(
            label="Categoría",
            options=[ft.dropdown.Option(c) for c in CATEGORIAS],
            value=item.categoria or "General",
            border_color=self.theme["primary"],
        )

        def _update(e):
            titulo = (titulo_field.value or "").strip()
            if not titulo:
                titulo_field.error_text = "El título es obligatorio"
                titulo_field.update()
                return
            item.titulo = titulo
            item.descripcion = (desc_field.value or "").strip()
            item.categoria = cat_dd.value or "General"
            item.color = CARD_COLORS.get(cat_dd.value, "#37474F")
            self.db.commit()
            self._close_dialog()
            self._rebuild_grid()
            self.grid_container.update()
            show_snack(self._pg, ft.SnackBar(
                content=ft.Text("✅ Meta actualizada"),
                bgcolor=self.theme["success"],
            ))

        self._current_dialog = ft.AlertDialog(
            title=ft.Text("Editar Meta", weight="bold"),
            content=ft.Container(
                content=ft.Column([
                    titulo_field,
                    ft.Container(height=8),
                    desc_field,
                    ft.Container(height=8),
                    cat_dd,
                ], tight=True),
                width=380,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.ElevatedButton(
                    "Actualizar",
                    bgcolor=self.theme["primary"],
                    color="black",
                    on_click=_update,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._current_dialog.open = True
        self._pg.overlay.append(self._current_dialog)
        self._pg.update()

    # ─────────────────────────────────────────────────────────────────────────
    # Eliminar
    # ─────────────────────────────────────────────────────────────────────────

    def _delete_item(self, item_id: int):
        item = self.db.query(VisionItem).filter(VisionItem.id == item_id).first()
        if item:
            titulo = item.titulo
            self.db.delete(item)
            self.db.commit()
            self._rebuild_grid()
            self.grid_container.update()
            show_snack(self._pg, ft.SnackBar(
                content=ft.Text(f"🗑 Meta «{titulo}» eliminada"),
                bgcolor=self.theme["error"],
            ))

    # ─────────────────────────────────────────────────────────────────────────
    # Helper
    # ─────────────────────────────────────────────────────────────────────────

    def _close_dialog(self):
        if hasattr(self, "_current_dialog") and self._current_dialog:
            self._current_dialog.open = False
            self._pg.update()
