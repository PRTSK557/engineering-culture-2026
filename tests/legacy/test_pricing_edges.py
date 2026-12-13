"""Межові випадки `calculate_order_total`.

Тестується лише публічна функція: мутанти курсу підміняють модуль цілим файлом,
і внутрішніх функцій у них немає. Очікувані значення пораховані вручну.

Щоб тест падав з однієї причини, де можна береться тип клієнта без знижки
(`guest`), без промокоду і з регіоном `local`, де доставка безплатна.
"""

from legacy.pricing import calculate_order_total


def total(items, customer_type="guest", promo_code=None, region="local"):
    return calculate_order_total(items, customer_type, promo_code, region)


def one(price, quantity=1):
    return [{"price": price, "quantity": quantity}]


# Позиції


def test_empty_order_costs_nothing():
    assert total([]) == 0


def test_line_with_zero_quantity_is_ignored():
    items = [{"price": 100, "quantity": 0}, {"price": 50, "quantity": 1}]

    assert total(items) == 50


def test_line_with_negative_quantity_is_ignored():
    items = [{"price": 100, "quantity": -2}, {"price": 50, "quantity": 1}]

    assert total(items) == 50


def test_line_with_negative_price_is_ignored():
    items = [{"price": -100, "quantity": 1}, {"price": 50, "quantity": 1}]

    assert total(items) == 50


def test_line_with_zero_price_adds_nothing():
    items = [{"price": 0, "quantity": 5}, {"price": 50, "quantity": 1}]

    assert total(items) == 50


def test_single_item_costs_its_price():
    assert total(one(70)) == 70


def test_lines_are_summed():
    items = [{"price": 100, "quantity": 2}, {"price": 50, "quantity": 3}]

    assert total(items) == 350


def test_result_is_rounded_to_cents():
    assert total(one(0.1, 3)) == 0.3


# Знижка за кількістю


def test_nine_items_do_not_get_the_bulk_discount():
    assert total(one(10, 9)) == 90


def test_ten_items_get_five_percent_off():
    assert total(one(10, 10)) == 95


def test_bulk_discount_counts_one_line_not_the_whole_order():
    items = [{"price": 10, "quantity": 5}, {"price": 10, "quantity": 5}]

    assert total(items) == 100


def test_bulk_discount_applies_only_to_its_own_line():
    items = [{"price": 10, "quantity": 10}, {"price": 100, "quantity": 1}]

    assert total(items) == 195


# Знижка за типом клієнта


def test_regular_at_exactly_500_gets_no_discount():
    assert total(one(500), "regular") == 500


def test_regular_above_500_gets_five_percent():
    assert total(one(600), "regular") == 570


def test_regular_at_exactly_1000_gets_five_percent_not_ten():
    assert total(one(1000), "regular") == 950


def test_regular_above_1000_gets_ten_percent():
    assert total(one(2000), "regular") == 1800


def test_vip_at_exactly_500_gets_no_discount():
    assert total(one(500), "vip") == 500


def test_vip_above_500_gets_ten_percent():
    assert total(one(600), "vip") == 540


def test_vip_at_exactly_1000_gets_ten_percent_not_fifteen():
    assert total(one(1000), "vip") == 900


def test_vip_above_1000_gets_fifteen_percent():
    assert total(one(2000), "vip") == 1700


def test_staff_at_exactly_500_gets_no_discount():
    assert total(one(500), "staff") == 500


def test_staff_above_500_gets_fifteen_percent():
    assert total(one(600), "staff") == 510


def test_staff_at_exactly_1000_gets_fifteen_percent_not_twenty():
    assert total(one(1000), "staff") == 850


def test_staff_above_1000_gets_twenty_percent():
    assert total(one(2000), "staff") == 1600


def test_unknown_customer_type_gets_no_discount():
    assert total(one(2000), "guest") == 2000


def test_customer_discount_is_counted_after_bulk_discount():
    # 60 * 10 = 600, мінус 5% за кількість = 570, мінус 5% regular = 541.5
    assert total(one(60, 10), "regular") == 541.5


def test_bulk_discount_can_drop_total_below_customer_threshold():
    # 52 * 10 = 520, мінус 5% за кількість = 494: це вже не більше 500
    assert total(one(52, 10), "regular") == 494


# Промокоди


def test_welcome_takes_five_percent_off():
    assert total(one(200), promo_code="WELCOME") == 190


def test_spring_takes_fifty_off_above_300():
    assert total(one(400), promo_code="SPRING") == 350


def test_spring_does_nothing_at_exactly_300():
    assert total(one(300), promo_code="SPRING") == 300


def test_spring_works_just_above_300():
    assert total(one(301), promo_code="SPRING") == 251


def test_spring_threshold_uses_total_after_bulk_discount():
    # 31.5 * 10 = 315, мінус 5% за кількість = 299.25: промокод не діє
    assert total(one(31.5, 10), promo_code="SPRING") == 299.25


def test_spring_is_applied_after_customer_discount():
    # 600 мінус 10% vip = 540, мінус 50 = 490
    assert total(one(600), "vip", "SPRING") == 490


def test_welcome_is_applied_after_customer_discount():
    # 2000 мінус 20% staff = 1600, мінус 5% = 1520
    assert total(one(2000), "staff", "WELCOME") == 1520


def test_unknown_promo_code_does_nothing():
    assert total(one(400), promo_code="SUMMER") == 400


def test_promo_code_is_case_sensitive():
    assert total(one(400), promo_code="welcome") == 400


# Доставка


def test_local_delivery_is_free():
    assert total(one(100), region="local") == 100


def test_national_delivery_costs_60_at_exactly_800():
    assert total(one(800), region="national") == 860


def test_national_delivery_is_free_above_800():
    assert total(one(801), region="national") == 801


def test_other_region_delivery_costs_150_at_exactly_800():
    assert total(one(800), region="international") == 950


def test_other_region_delivery_costs_100_above_800():
    assert total(one(801), region="international") == 901


def test_any_unknown_region_is_charged_as_other_region():
    assert total(one(100), region="abroad") == 250


def test_empty_national_order_still_pays_delivery():
    assert total([], region="national") == 60


def test_delivery_threshold_uses_total_after_discounts():
    # 840 мінус 5% regular = 798: це не більше 800, тому доставка 60
    assert total(one(840), "regular", region="national") == 858


def test_delivery_threshold_uses_total_after_promo():
    # 850 мінус 50 за SPRING = 800: доставка ще платна
    assert total(one(850), promo_code="SPRING", region="national") == 860
