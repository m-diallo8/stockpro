from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Retourne la valeur d'un dictionnaire par sa clé."""
    if dictionary and key in dictionary:
        return dictionary[key]
    return None