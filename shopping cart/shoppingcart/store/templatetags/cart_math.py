from django import template

register = template.Library()

@register.filter
def mul(qty, price):
    return float(qty) * float(price)
