"""
show_snack — helper para mostrar SnackBar en Flet 0.82+
Uso: from utils.snack import show_snack; show_snack(page, "Mensaje")
"""
import flet as ft


def show_snack(page, snackbar: ft.SnackBar):
    """Añade el SnackBar al overlay de la página y lo muestra."""
    snackbar.open = True
    page.overlay.append(snackbar)
    page.update()
