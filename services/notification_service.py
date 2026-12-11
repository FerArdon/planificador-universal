import flet as ft
import asyncio
from datetime import datetime, timedelta
from database import Notificacion, Tarea, Finanza, get_session
from utils.currency import format_money


class NotificationService:
    """
    Servicio de notificaciones en segundo plano.

    Uso en main.py:
        notif_service = NotificationService(page, user, state, navigate_to)
        page.run_task(notif_service.start)

    Para detenerlo (p.ej. al cerrar sesión):
        notif_service.stop()
    """

    def __init__(self, page, user, state, on_navigate):
        self.page        = page
        self.user        = user
        # Se guarda el dict "state" completo (no state["theme"] por valor): así,
        # cuando el usuario cambia de tema en caliente, los toasts siguen el
        # tema actual en vez de quedarse con el que había al iniciar sesión.
        self.state       = state
        self.on_navigate = on_navigate
        self.running     = True
        self._last_hydration_check = datetime.now()

    @property
    def theme(self):
        return self.state["theme"]

    # ─────────────────────────────────────────────────────────────────────────
    # Loop principal
    # ─────────────────────────────────────────────────────────────────────────

    async def start(self):
        """Loop asíncrono — se ejecuta con page.run_task(notif_service.start)."""
        while self.running:
            try:
                await self._check_notifications()
            except Exception as e:
                print(f"[NotificationService] Error en ciclo: {e}")
            await asyncio.sleep(60)  # revisa cada minuto

    def stop(self):
        """Detiene el loop al llamar desde logout o cierre de sesión."""
        self.running = False

    # ─────────────────────────────────────────────────────────────────────────
    # Revisión de notificaciones
    # ─────────────────────────────────────────────────────────────────────────

    async def _check_notifications(self):
        db = get_session()
        try:
            now = datetime.now()

            # 1. Notificaciones programadas pendientes
            due = db.query(Notificacion).filter(
                Notificacion.user_id    == self.user.id,
                Notificacion.notificada == False,
                Notificacion.fecha_programada <= now
            ).all()
            for notif in due:
                self._show_toast(notif.titulo, notif.mensaje)
                notif.notificada = True
            if due:
                db.commit()

            # 2. Recordatorio de hidratación (cada 2 horas)
            if now - self._last_hydration_check >= timedelta(hours=2):
                self._create_notification(
                    db,
                    "Hidratación 💧",
                    "Es momento de beber un vaso de agua.",
                    "hidratacion"
                )
                self._last_hydration_check = now

            # 3. Tareas que vencen en los próximos 30 minutos
            tasks_due = db.query(Tarea).filter(
                Tarea.user_id    == self.user.id,
                Tarea.completada == False,
                Tarea.fecha_entrega <= now + timedelta(minutes=30),
                Tarea.fecha_entrega >= now
            ).all()
            for task in tasks_due:
                already_notified = db.query(Notificacion).filter(
                    Notificacion.user_id == self.user.id,
                    Notificacion.titulo  == f"Recordatorio: {task.titulo}",
                    Notificacion.tipo    == "tarea"
                ).first()
                if not already_notified:
                    self._create_notification(
                        db,
                        f"Recordatorio: {task.titulo}",
                        "Tu tarea vence pronto.",
                        "tarea"
                    )

            # 4. Alerta financiera (gastos > 1,000.00 en el mes, en la moneda del usuario)
            monthly_expenses = db.query(Finanza).filter(
                Finanza.user_id == self.user.id,
                Finanza.tipo    == "Egreso",
                Finanza.fecha   >= datetime(now.year, now.month, 1)
            ).all()
            total_exp = sum(f.monto for f in monthly_expenses)
            if total_exp > 1000:
                already_notified = db.query(Notificacion).filter(
                    Notificacion.user_id       == self.user.id,
                    Notificacion.tipo          == "finanzas",
                    Notificacion.fecha_creacion >= datetime(now.year, now.month, 1)
                ).first()
                if not already_notified:
                    self._create_notification(
                        db,
                        "Alerta Financiera 💳",
                        f"Has superado los {format_money(1000, self.user)} de gastos este mes ({format_money(total_exp, self.user)}).",
                        "finanzas"
                    )

            # 5. Recordatorio de diario a las 9 PM (solo una vez por día)
            if now.hour == 21 and now.minute < 2:
                today_start = datetime(now.year, now.month, now.day)
                already_notified = db.query(Notificacion).filter(
                    Notificacion.user_id       == self.user.id,
                    Notificacion.tipo          == "diario",
                    Notificacion.fecha_creacion >= today_start
                ).first()
                if not already_notified:
                    self._create_notification(
                        db,
                        "Diario 📓",
                        "¿Cómo fue tu día? No olvides escribir en tu diario.",
                        "diario"
                    )

        except Exception as e:
            print(f"[NotificationService] Error en _check_notifications: {e}")
        finally:
            # Siempre cerrar la sesión, incluso si hay excepción
            db.close()

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _create_notification(self, db, title, msg, type_notif):
        """Persiste la notificación en DB y la muestra como toast."""
        new_notif = Notificacion(
            titulo=title,
            mensaje=msg,
            tipo=type_notif,
            user_id=self.user.id,
            fecha_programada=datetime.now()
        )
        db.add(new_notif)
        db.commit()
        self._show_toast(title, msg)

    def _show_toast(self, title, message):
        """Muestra un SnackBar dentro de la app."""
        try:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Row([
                    ft.Icon(ft.icons.NOTIFICATIONS_ACTIVE, color="white"),
                    ft.Column([
                        ft.Text(title,   weight="bold", size=14, color="white"),
                        ft.Text(message, size=12,              color="white"),
                    ], spacing=2),
                ]),
                bgcolor=self.theme["primary"],
                duration=5000,
                action="Ver",
                on_action=lambda _: self.on_navigate("notifications")
            )
            self.page.snack_bar.open = True
            self.page.update()
        except Exception as e:
            print(f"[NotificationService] Error mostrando toast: {e}")
