"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

HIGH_TIER_TOTAL = 1000
LOW_TIER_TOTAL = 500
REGULAR_HIGH_TIER_DISCOUNT = 0.1
REGULAR_LOW_TIER_DISCOUNT = 0.05
VIP_HIGH_TIER_DISCOUNT = 0.15
VIP_LOW_TIER_DISCOUNT = 0.1
STAFF_HIGH_TIER_DISCOUNT = 0.2
STAFF_LOW_TIER_DISCOUNT = 0.15

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

FREE_DELIVERY_TOTAL = 800
NATIONAL_DELIVERY = 60
OTHER_REGION_DELIVERY = 150
OTHER_REGION_DELIVERY_ABOVE_FREE_TOTAL = 100


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        if item["quantity"] > 0:
            if item["price"] > 0:
                line = item["price"] * item["quantity"]
                if item["quantity"] >= BULK_QUANTITY:
                    line = line - line * BULK_DISCOUNT
                total = total + line

    if customer_type == "regular":
        if total > HIGH_TIER_TOTAL:
            total = total - total * REGULAR_HIGH_TIER_DISCOUNT
        elif total > LOW_TIER_TOTAL:
            total = total - total * REGULAR_LOW_TIER_DISCOUNT
    elif customer_type == "vip":
        if total > HIGH_TIER_TOTAL:
            total = total - total * VIP_HIGH_TIER_DISCOUNT
        elif total > LOW_TIER_TOTAL:
            total = total - total * VIP_LOW_TIER_DISCOUNT
    elif customer_type == "staff":
        if total > HIGH_TIER_TOTAL:
            total = total - total * STAFF_HIGH_TIER_DISCOUNT
        elif total > LOW_TIER_TOTAL:
            total = total - total * STAFF_LOW_TIER_DISCOUNT

    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING":
        if total > SPRING_MIN_TOTAL:
            total = total - SPRING_DISCOUNT_AMOUNT

    if region == "local":
        delivery = 0
    elif region == "national":
        if total > FREE_DELIVERY_TOTAL:
            delivery = 0
        else:
            delivery = NATIONAL_DELIVERY
    else:
        if total > FREE_DELIVERY_TOTAL:
            delivery = OTHER_REGION_DELIVERY_ABOVE_FREE_TOTAL
        else:
            delivery = OTHER_REGION_DELIVERY

    total = total + delivery
    if total < 0:
        total = 0
    return round(total, 2)
