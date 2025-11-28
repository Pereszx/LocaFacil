# utils/custom_filters.py

def currency_filter(value):
    """Formata um valor numérico como moeda brasileira (R$)"""
    try:
        # Converte para float, se necessário, e formata com duas casas decimais
        return f"R$ {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return value

def date_filter(value, format='%d/%m/%Y'):
    """Formata um objeto datetime para string"""
    if value is None:
        return ""
    return value.strftime(format)

def register_filters(app):
    """Registra os filtros customizados no ambiente Jinja2 do Flask"""
    app.jinja_env.filters['currency'] = currency_filter
    app.jinja_env.filters['date'] = date_filter
