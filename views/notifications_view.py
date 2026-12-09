import flet as ft
from datetime import datetime
from database import Notificacion, get_session

class NotificationCenterView(ft.Container):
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
        
        # Header
        header = ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=self.on_back, icon_color=theme["primary"]),
            ft.Text("Centro de Notificaciones", size=28, weight="bold", color=theme["text_primary"]),
            ft.Container(expand=True),
            ft.TextButton("Marcar todas como leídas", on_click=self.mark_all_read, style=ft.ButtonStyle(color=theme["primary"]))
        ], spacing=10)
        
        self.notifications_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        
        self.content = ft.Column([
            header,
            ft.Container(height=20),
            self.notifications_column
        ])
        
        self.load_notifications()

    def load_notifications(self):
        self.notifications_column.controls.clear()
        notifs = self.db.query(Notificacion).filter(
            Notificacion.user_id == self.user.id
        ).order_by(Notificacion.fecha_creacion.desc()).all()
        
        if not notifs:
            self.notifications_column.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.icons.NOTIFICATIONS_OFF_OUTLINED, size=50, color=self.theme["text_secondary"]),
                        ft.Text("No tienes notificaciones", color=self.theme["text_secondary"])
                    ], alignment="center", horizontal_alignment="center"),
                    expand=True,
                    alignment=ft.Alignment(0, 0)
                )
            )
        else:
            for n in notifs:
                self.notifications_column.controls.append(self.build_notif_card(n))

    def build_notif_card(self, n):
        icon_map = {
            "tarea": "check_circle_outline",
            "hidratacion": ft.icons.WATER_DROP,
            "finanzas": ft.icons.ATTACH_MONEY,
            "diario": ft.icons.BOOK
        }
        
        return ft.Container(
            content=ft.Row([
                ft.Container(
                    content=ft.Icon(icon_map.get(n.tipo, ft.icons.NOTIFICATIONS), color="black"),
                    bgcolor=self.theme["primary"] if not n.leida else self.theme["bg_light"],
                    padding=10,
                    border_radius=10
                ),
                ft.Column([
                    ft.Text(n.titulo, weight="bold", color=self.theme["text_primary"]),
                    ft.Text(n.mensaje, size=13, color=self.theme["text_secondary"]),
                    ft.Text(n.fecha_creacion.strftime("%d %b, %H:%M"), size=11, color=self.theme["accent"]),
                ], spacing=2, expand=True),
                ft.PopupMenuButton(
                    items=[
                        ft.PopupMenuItem(text="Posponer (15m)", icon=ft.icons.SNOOZE, on_click=lambda _: self.snooze(n, 15)),
                        ft.PopupMenuItem(text="Posponer (1h)", icon=ft.icons.SNOOZE, on_click=lambda _: self.snooze(n, 60)),
                        ft.PopupMenuItem(text="Eliminar", icon=ft.icons.DELETE_OUTLINE, on_click=lambda _: self.delete_notif(n)),
                    ]
                ) if not n.leida else ft.IconButton(ft.icons.DELETE_OUTLINE, on_click=lambda _: self.delete_notif(n))
            ], spacing=15),
            padding=15,
            bgcolor=self.theme["bg_medium"] if n.leida else "rgba(212, 175, 55, 0.05)",
            border_radius=12,
            border=ft.border.all(1, self.theme["primary"] if not n.leida else "transparent"),
            on_click=lambda _: self.mark_read(n)
        )

    def mark_read(self, n):
        n.leida = True
        self.db.commit()
        self.load_notifications()

    def mark_all_read(self, e):
        self.db.query(Notificacion).filter(
            Notificacion.user_id == self.user.id,
            Notificacion.leida == False
        ).update({Notificacion.leida: True})
        self.db.commit()
        self.load_notifications()

    def snooze(self, n, minutes):
        from datetime import datetime, timedelta
        n.fecha_programada = datetime.now() + timedelta(minutes=minutes)
        n.leida = False 
        n.notificada = False
        self.db.commit()
        self.load_notifications()
        self._pg.show_dialog(ft.SnackBar(content=ft.Text(f"Pospuesto por {minutes} minutos")))

    def delete_notif(self, n):
        self.db.delete(n)
        self.db.commit()
        self.load_notifications()
