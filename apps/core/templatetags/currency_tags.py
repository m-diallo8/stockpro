from django import template
from decimal import Decimal, InvalidOperation

register = template.Library()

@register.filter
def fcfa(value):
    """Formater un montant en FCFA"""
    try:
        if value is None:
            return "0 FCFA"
        if isinstance(value, str):
            value = value.replace(' ', '').replace(',', '.')
        value = Decimal(str(value))
        return f"{value:,.0f} FCFA".replace(',', ' ')
    except (InvalidOperation, ValueError, TypeError):
        return "0 FCFA"

@register.filter
def fcfa_decimal(value):
    """Formater avec 2 décimales"""
    try:
        if value is None:
            return "0,00 FCFA"
        if isinstance(value, str):
            value = value.replace(' ', '').replace(',', '.')
        value = Decimal(str(value))
        return f"{value:,.2f} FCFA".replace(',', ' ').replace('.', ',')
    except (InvalidOperation, ValueError, TypeError):
        return "0,00 FCFA"

@register.filter
def fcfa_raw(value):
    """Sans le symbole FCFA"""
    try:
        if value is None:
            return "0"
        if isinstance(value, str):
            value = value.replace(' ', '').replace(',', '.')
        value = Decimal(str(value))
        return f"{value:,.0f}".replace(',', ' ')
    except (InvalidOperation, ValueError, TypeError):
        return "0"