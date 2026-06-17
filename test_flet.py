import flet as ft

def main(page: ft.Page):
    page.title = "Flet Test"
    page.bgcolor = "white"
    
    c1 = ft.Container(content=ft.Text("SIDEBAR (BLUE)", color="white"), bgcolor="blue", width=200, expand=False)
    c2 = ft.Container(content=ft.Text("CONTENT (RED)", color="white"), bgcolor="red", expand=True)
    
    row = ft.Row([c1, c2], expand=True)
    
    page.add(row)
    page.update()

if __name__ == "__main__":
    ft.app(target=main)
