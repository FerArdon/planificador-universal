def format_fer(valor, es_medida=False):
    """
    Estándar de Ingeniería FER:
    - Coma (,) para miles, punto (.) para decimales.
    - es_medida=True: 2 decimales (ej. 1,500.00).
    - es_medida=False: 0 decimales (ej. 2,026).
    """
    try:
        num = float(valor)
        if es_medida:
            return "{:,.2f}".format(num)
        else:
            return "{:,.0f}".format(num)
    except (ValueError, TypeError):
        return "0"
