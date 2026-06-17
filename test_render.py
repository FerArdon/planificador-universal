"""
Test mínimo de rendering en Flet 0.84
Correr: python test_render.py
- "FUNCIONA" en rojo = texto OK
- Ícono dorado = ft.Icons.HOME renderiza OK
- Botón visible = ft.Button renderiza OK
"""
import flet as ft


def main(page: ft.Page):
    page.bgcolor = "#121212"
    page.title = "Test Flet 0.84"

    col = ft.Column([
        ft.Text("FUNCIONA", size=60, color="red", weight="bold"),
        ft.Text("Texto blanco:", size=18, color="white"),
        ft.Container(
            content=ft.Text("Contenedor oscuro", color="white", size=16),
            bgcolor="#2A2A35",
            padding=20,
            border_radius=10,
            width=400,
        ),
        # Ícono con ft.Icons (API actual Flet 0.80+)
        ft.Icon(ft.Icons.HOME, color="yellow", size=40),
        ft.Text("↑ Debe verse un ícono amarillo", color="white", size=14),
        # Botón actualizado (ElevatedButton deprecado)
        ft.Button("Botón de prueba", on_click=lambda _: print("¡Click!")),
        ft.Text("↑ Debe verse un botón", color="white", size=14),
    ], spacing=20, horizontal_alignment="center")

    page.add(ft.Container(content=col, expand=True, padding=40))
    print("✅ test_render: página cargada")


ft.run(main)
