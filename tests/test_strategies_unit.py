import pytest
from domain.pricing import LineItem, compute_subtotal, NoDiscount, PercentageDiscount, BulkItemDiscount, CompositeStrategy, HappyHourDiscount


def sample_items():
    return [
        LineItem("A", qty=2, unit_price=10.0),  # 20
        LineItem("B", qty=5, unit_price=3.0),   # 15
    ]  # subtotal = 35


def test_no_discount():
    items = sample_items()
    subtotal = compute_subtotal(items)
    total = NoDiscount().calculate(items, subtotal)
    assert total == 35.00


@pytest.mark.parametrize("percent, expected", [(10, 31.5), (0, 35.0), (100, 0.0)])
def test_percentage_discount(percent, expected):
    items = sample_items()
    subtotal = compute_subtotal(items)
    total = PercentageDiscount(percent).calculate(items, subtotal)
    assert total == expected


def test_bulk_item_discount_applies_per_item_when_threshold_met():
    items = sample_items()  # B has qty 5
    subtotal = compute_subtotal(items)  # 35
    total = BulkItemDiscount(sku="B", threshold=5, per_item_off=0.5).calculate(items, subtotal)
    # 5 items of B get 0.5 off each => 2.5 off
    assert total == 32.5


def test_composite_applies_in_order():
    items = sample_items()  # subtotal 35
    subtotal = compute_subtotal(items)
    # First 10% off => 31.5, then bulk: - (5 * 0.5) = -2.5 => 29.0
    comp = CompositeStrategy([PercentageDiscount(10), BulkItemDiscount("B", 5, 0.5)])
    assert comp.calculate(items, subtotal) == 29.0


def test_happy_hour_discount():
    """Test the creative Happy Hour strategy with drinks and food items."""
    items = [
        LineItem("BEER", qty=4, unit_price=6.0),    # BOGO: 2 free = $12 discount
        LineItem("BURGER", qty=2, unit_price=12.0),  # 25% off food = $6 discount
        LineItem("FRIES", qty=1, unit_price=4.0),   # 25% off food = $1 discount
    ]  # subtotal = 52, total discount = 19, final = 33
    subtotal = compute_subtotal(items)
    total = HappyHourDiscount().calculate(items, subtotal)
    assert total == 33.0
