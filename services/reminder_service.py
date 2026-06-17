"""
Servicio de recordatorios — revisa cada 30 segundos si hay tareas con
recordatorio vencido y dispara una notificación de Windows + callback a la UI.
"""
import threading
import subprocess
import datetime


class ReminderService:
    _thread: threading.Thread = None
    _running: bool = False
    _page = None          # Referencia a ft.Page para actualizar UI
    _on_reminder = None   # Callback(tarea) para mostrar snack en la UI

    # ------------------------------------------------------------------
    # Arranque y parada
    # ------------------------------------------------------------------
    @classmethod
    def start(cls, page, on_reminder_callback=None):
        cls._page = page
        cls._on_reminder = on_reminder_callback
        if cls._running:
            return
        cls._running = True
        cls._thread = threading.Thread(target=cls._loop, daemon=True, name="ReminderService")
        cls._thread.start()
        print(" ReminderService iniciado")

    @classmethod
    def stop(cls):
        cls._running = False

    # ------------------------------------------------------------------
    # Bucle principal
    # ------------------------------------------------------------------
    @classmethod
    def _loop(cls):
        while cls._running:
            try:
                cls._check_reminders()
            except Exception as ex:
                print(f" ReminderService error: {ex}")
            # Esperar 30 segundos antes de la siguiente comprobacion
            threading.Event().wait(30)

    @classmethod
    def _check_reminders(cls):
        from database import get_session, Tarea
        db = get_session()
        try:
            ahora = datetime.datetime.now()
            pendientes = (
                db.query(Tarea)
                .filter(
                    Tarea.recordatorio != None,
                    Tarea.recordatorio <= ahora,
                    Tarea.recordatorio_notificado == False,
                    Tarea.completada == False,
                )
                .all()
            )

            for tarea in pendientes:
                tarea.recordatorio_notificado = True
                db.commit()
                cls._notify(tarea)

        finally:
            db.close()

    # ------------------------------------------------------------------
    # Notificacion Windows (PowerShell toast) + UI callback
    # ------------------------------------------------------------------
    @classmethod
    def _notify(cls, tarea):
        titulo = tarea.titulo[:80]
        hora_str = tarea.recordatorio.strftime("%H:%M")

        # 1. Notificacion nativa de Windows via PowerShell (sin dependencias extra)
        try:
            ps_script = (
                "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType=WindowsRuntime] | Out-Null; "
                "[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType=WindowsRuntime] | Out-Null; "
                "$template = [Windows.UI.Notifications.ToastTemplateType]::ToastText02; "
                "$xml = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent($template); "
                f"$xml.GetElementsByTagName('text')[0].AppendChild($xml.CreateTextNode('Recordatorio {hora_str}')) | Out-Null; "
                f"$xml.GetElementsByTagName('text')[1].AppendChild($xml.CreateTextNode('{titulo}')) | Out-Null; "
                "$toast = [Windows.UI.Notifications.ToastNotification]::new($xml); "
                "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Planificador Universal').Show($toast);"
            )
            subprocess.Popen(
                ["powershell", "-WindowStyle", "Hidden", "-Command", ps_script],
                creationflags=0x08000000,   # CREATE_NO_WINDOW
                shell=False,
            )
        except Exception as ex:
            print(f" Toast notification fallo: {ex}")

        # 2. Callback a la UI de Flet (snackbar)
        if cls._page and cls._on_reminder:
            try:
                cls._on_reminder(tarea)
            except Exception as ex:
                print(f" UI reminder callback fallo: {ex}")
