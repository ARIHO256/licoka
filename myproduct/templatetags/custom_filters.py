# myproduct/templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter
def sum_values(queryset, field):
    return sum(getattr(obj, field) for obj in queryset)
