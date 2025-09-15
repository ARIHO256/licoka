from django import template

register = template.Library()

@register.filter
def subtract(value, arg):
    return value - arg

from django import template



@register.filter
def subtract(value, arg):
    try:
        return value - arg
    except (TypeError, ValueError):
        return value