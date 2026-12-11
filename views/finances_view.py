import flet as ft
from datetime import datetime
from utils.currency import format_money

class FinancesView(ft.Container):
    def __init__(self, page, theme, on_navigate, on_back, db, user):
        super().__init__()
        self._pg = page
        self.theme = theme
        self.db = db
        self.user = user
        
        self.expand = True
        self.bgcolor = theme["bg_dark"]
        self.padding = 30
        
        # Header
        header = ft.Row([
            ft.IconButton(
                icon=ft.icons.ARROW_BACK,
                icon_color=theme["primary"],
                on_click=on_back
            ),
            ft.Text("Gestión Financiera", size=28, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
        ], spacing=10)
        
        # Calculador de balance
        balance = self.calcular_balance()
        
        balance_card = ft.Container(
            content=ft.Column([
                ft.Text("Balance Total", size=16, color=theme["text_secondary"]),
                ft.Text(
                    format_money(balance, self.user),
                    size=36,
                    weight=ft.FontWeight.BOLD,
                    color=theme["success"] if balance >= 0 else theme["error"]
                ),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
            bgcolor=theme["bg_medium"],
            padding=30,
            border_radius=12,
            alignment=ft.Alignment(0, 0),
        )
        
        # Formulario para nueva transacción
        self.descripcion_input = ft.TextField(
            hint_text="Descripción",
            border_color=theme["accent"],
            color=theme["text_primary"],
        )
        
        self.monto_input = ft.TextField(
            hint_text="Monto",
            border_color=theme["accent"],
            color=theme["text_primary"],
            keyboard_type=ft.KeyboardType.NUMBER,
            width=150
        )
        
        self.tipo_dropdown = ft.Dropdown(
            hint_text="Tipo",
            options=[
                ft.dropdown.Option("Ingreso"),
                ft.dropdown.Option("Egreso"),
            ],
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=150
        )

        self.categoria_dropdown = ft.Dropdown(
            hint_text="Categoría",
            options=[
                ft.dropdown.Option("Alimentación"),
                ft.dropdown.Option("Transporte"),
                ft.dropdown.Option("Vivienda"),
                ft.dropdown.Option("Salud"),
                ft.dropdown.Option("Entretenimiento"),
                ft.dropdown.Option("Salario"),
                ft.dropdown.Option("Otro"),
            ],
            border_color=theme["accent"],
            color=theme["text_primary"],
            width=170
        )

        add_button = ft.Button(
            "Agregar",
            icon=ft.icons.ADD,
            bgcolor=theme["primary"],
            color="#000000",
            on_click=self.agregar_transaccion
        )
        
        form = ft.Row([
            self.descripcion_input,
            self.monto_input,
            self.tipo_dropdown,
            self.categoria_dropdown,
            add_button
        ], spacing=10, wrap=True)
        
        # Lista de transacciones (paginada: se cargan de 20 en 20)
        self.pagina_size = 20
        self.visible_count = self.pagina_size
        self.transacciones_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)
        self.cargar_mas_btn = ft.OutlinedButton(
            "Cargar más",
            icon=ft.icons.EXPAND_MORE,
            on_click=self._cargar_mas,
            visible=False,
        )
        self.cargar_transacciones()

        # Contenido
        self.content = ft.Column([
            header,
            ft.Container(height=20),
            balance_card,
            ft.Container(height=30),
            ft.Text("Nueva Transacción", size=18, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
            ft.Container(height=10),
            form,
            ft.Container(height=30),
            ft.Text("Transacciones Recientes", size=18, weight=ft.FontWeight.BOLD, color=theme["text_primary"]),
            ft.Container(height=10),
            self.transacciones_list,
            ft.Container(height=10),
            ft.Row([self.cargar_mas_btn], alignment=ft.MainAxisAlignment.CENTER),
        ], scroll=ft.ScrollMode.AUTO, spacing=0)
    
    def calcular_balance(self):
        from database import Finanza
        transacciones = self.db.query(Finanza).filter(Finanza.user_id == self.user.id).all()
        
        ingresos = sum(t.monto for t in transacciones if t.tipo == "Ingreso")
        egresos = sum(t.monto for t in transacciones if t.tipo == "Egreso")
        
        return ingresos - egresos
    
    def cargar_transacciones(self):
        from database import Finanza
        self.transacciones_list.controls.clear()

        base_query = self.db.query(Finanza).filter(Finanza.user_id == self.user.id)
        total = base_query.count()
        transacciones = base_query.order_by(Finanza.fecha.desc()).limit(self.visible_count).all()

        if not transacciones:
            self.transacciones_list.controls.append(
                ft.Text("No hay transacciones registradas", color=self.theme["text_secondary"], italic=True)
            )
        else:
            for trans in transacciones:
                self.transacciones_list.controls.append(self._crear_transaccion_card(trans))

        restantes = total - len(transacciones)
        self.cargar_mas_btn.visible = restantes > 0
        self.cargar_mas_btn.content = f"Cargar más ({restantes} restantes)" if restantes > 0 else "Cargar más"
        try:
            if self.cargar_mas_btn.page:
                self.cargar_mas_btn.update()
        except RuntimeError:
            pass  # el control aún no se agregó a la página (primera carga en __init__)

    def _cargar_mas(self, e):
        self.visible_count += self.pagina_size
        self.cargar_transacciones()
        self._pg.update()
    
    def _crear_transaccion_card(self, trans):
        es_ingreso = trans.tipo == "Ingreso"
        fecha_str = trans.fecha.strftime("%d/%m/%Y")
        
        return ft.Container(
            content=ft.Row([
                ft.Icon(
                    ft.icons.ARROW_UPWARD if es_ingreso else ft.icons.ARROW_DOWNWARD,
                    color=self.theme["success"] if es_ingreso else self.theme["error"],
                    size=20
                ),
                ft.Column([
                    ft.Text(trans.descripcion, color=self.theme["text_primary"], weight=ft.FontWeight.W_500),
                    ft.Text(f"{fecha_str} · {trans.categoria or 'Otro'}", color=self.theme["text_secondary"], size=12),
                ], expand=True, spacing=5),
                ft.Text(
                    format_money(trans.monto, self.user),
                    color=self.theme["success"] if es_ingreso else self.theme["error"],
                    weight=ft.FontWeight.BOLD,
                    size=16
                ),
                ft.IconButton(
                    icon=ft.icons.DELETE_OUTLINE,
                    icon_color=self.theme["error"],
                    on_click=lambda e, t=trans: self._confirm_eliminar_transaccion(t)
                )
            ], spacing=15, alignment=ft.MainAxisAlignment.START),
            bgcolor=self.theme["bg_medium"],
            padding=15,
            border_radius=8,
        )
    
    def agregar_transaccion(self, e):
        if (self.descripcion_input.value.strip() and 
            self.monto_input.value.strip() and 
            self.tipo_dropdown.value):
            
            from database import Finanza
            try:
                nueva = Finanza(
                    descripcion=self.descripcion_input.value.strip(),
                    monto=float(self.monto_input.value),
                    tipo=self.tipo_dropdown.value,
                    categoria=self.categoria_dropdown.value or "Otro",
                    user_id=self.user.id
                )
                self.db.add(nueva)
                self.db.commit()

                # Limpiar campos
                self.descripcion_input.value = ""
                self.monto_input.value = ""
                self.tipo_dropdown.value = None
                self.categoria_dropdown.value = None
                
                # Recargar
                self.cargar_transacciones()
                # Update balance card
                self.content.controls[2] = self._actualizar_balance_card()
                self._pg.update()
            except ValueError:
                self._pg.show_dialog(ft.SnackBar(content=ft.Text("Monto inválido")))
    
    def _confirm_eliminar_transaccion(self, trans):
        def confirmar(e):
            self._pg.pop_dialog()
            self.eliminar_transaccion(trans)

        dialog = ft.AlertDialog(
            title=ft.Text("¿Eliminar transacción?"),
            content=ft.Text(f"\"{trans.descripcion}\" por {format_money(trans.monto, self.user)}. Esta acción no se puede deshacer."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self._pg.pop_dialog()),
                ft.Button("Eliminar", bgcolor=self.theme["error"], color="white", on_click=confirmar),
            ],
        )
        self._pg.show_dialog(dialog)

    def eliminar_transaccion(self, trans):
        self.db.delete(trans)
        self.db.commit()
        self.cargar_transacciones()
        self.content.controls[2] = self._actualizar_balance_card()
        self._pg.update()
    
    def _actualizar_balance_card(self):
        balance = self.calcular_balance()
        return ft.Container(
            content=ft.Column([
                ft.Text("Balance Total", size=16, color=self.theme["text_secondary"]),
                ft.Text(
                    format_money(balance, self.user),
                    size=36,
                    weight=ft.FontWeight.BOLD,
                    color=self.theme["success"] if balance >= 0 else self.theme["error"]
                ),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
            bgcolor=self.theme["bg_medium"],
            padding=30,
            border_radius=12,
            alignment=ft.Alignment(0, 0),
        )
