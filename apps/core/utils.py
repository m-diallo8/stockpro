"""
Utility functions for STOCKPRO.
"""
from decimal import Decimal, ROUND_HALF_UP


def format_fcfa(amount, decimal_places=0):
    """
    Format a number as FCFA currency.
    
    Args:
        amount: The amount to format
        decimal_places: Number of decimal places (default 0)
    
    Returns:
        str: Formatted FCFA string
    """
    try:
        amount = Decimal(str(amount))
        amount = amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        if decimal_places == 0:
            formatted = f"{amount:,.0f}"
        else:
            formatted = f"{amount:,.2f}"
        
        # Remplacer les virgules par des espaces (séparateur de milliers français)
        formatted = formatted.replace(',', ' ')
        # Remplacer le point décimal par une virgule
        formatted = formatted.replace('.', ',')
        
        return f"{formatted} FCFA"
    except (ValueError, TypeError):
        return "0 FCFA"


def parse_fcfa(fcfa_string):
    """
    Parse a FCFA string back to Decimal.
    
    Args:
        fcfa_string: String like "15 000 FCFA" or "15 000,50 FCFA"
    
    Returns:
        Decimal: The parsed amount
    """
    try:
        # Enlever "FCFA" et les espaces
        clean = fcfa_string.replace('FCFA', '').replace(' ', '').replace(',', '.')
        return Decimal(clean)
    except:
        return Decimal('0')