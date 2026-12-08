"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

HIGH_TIER_TOTAL = 1000
LOW_TIER_TOTAL = 500
# Знижка за тип клієнта: (сума понад HIGH_TIER_TOTAL, сума понад LOW_TIER_TOTAL).
CUSTOMER_DISCOUNTS = {
    "regular": (0.1, 0.05),
    "vip": (0.15, 0.1),
    "staff": (0.2, 0.15),
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

FREE_DELIVERY_TOTAL = 800
NATIONAL_DELIVERY = 60
OTHER_REGION_DELIVERY = 150
OTHER_REGION_DELIVERY_ABOVE_FREE_TOTAL = 100


def _minus_percent(amount, rate):
    return amount - amount * rate


def _items_total(items):
    total = 0
    for item in items:
        if not (item["quantity"] > 0 and item["price"] > 0):
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_QUANTITY:
            line = _minus_percent(line, BULK_DISCOUNT)
        total = total + line
    return total


def _customer_discounts(customer_type):
    # Порівняння, а не `in` по словнику: як і раніше, будь-яке значення без
    # знижки просто пропускається, навіть нехешоване.
    for name, discounts in CUSTOMER_DISCOUNTS.items():
        if customer_type == name:
            return discounts
    return None


def _apply_customer_discount(total, customer_type):
    discounts = _customer_discounts(customer_type)
    if discounts is None:
        return total
    high_tier_discount, low_tier_discount = discounts
    if total > HIGH_TIER_TOTAL:
        return _minus_percent(total, high_tier_discount)
    if total > LOW_TIER_TOTAL:
        return _minus_percent(total, low_tier_discount)
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return _minus_percent(total, WELCOME_DISCOUNT)
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    above_free_total = total > FREE_DELIVERY_TOTAL
    if region == "national":
        return 0 if above_free_total else NATIONAL_DELIVERY
    return OTHER_REGION_DELIVERY_ABOVE_FREE_TOTAL if above_free_total else OTHER_REGION_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_total(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total = total + _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
