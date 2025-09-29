from __future__ import annotations
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass(frozen=True)
class LineItem:
    sku: str
    qty: int
    unit_price: float


class PricingStrategy(ABC):
    @abstractmethod
    def calculate(self, items: list[LineItem], subtotal: float) -> float:
        """Calculate the final price given items and subtotal."""
        pass


class NoDiscount(PricingStrategy):
    def calculate(self, items: list[LineItem], subtotal: float) -> float:
        """Return the original subtotal without any changes."""
        return subtotal


class PercentageDiscount(PricingStrategy):
    def __init__(self, percent: float) -> None:
        if percent < 0 or percent > 100:
            raise ValueError("Percentage must be between 0 and 100")
        self.percent = percent

    def calculate(self, items: list[LineItem], subtotal: float) -> float:
        """Apply percentage discount to the subtotal."""
        discount = subtotal * (self.percent / 100)
        return round(subtotal - discount, 2)


class BulkItemDiscount(PricingStrategy):
    """If any single item's quantity >= threshold, apply a per-item discount for that SKU."""
    def __init__(self, sku: str, threshold: int, per_item_off: float) -> None:
        self.sku = sku
        self.threshold = threshold
        self.per_item_off = per_item_off

    def calculate(self, items: list[LineItem], subtotal: float) -> float:
        """Apply bulk discount if the specified SKU meets the threshold."""
        discount = 0
        for item in items:
            if item.sku == self.sku and item.qty >= self.threshold:
                discount += item.qty * self.per_item_off
        return round(subtotal - discount, 2)


class CompositeStrategy(PricingStrategy):
    """Compose multiple strategies; apply in order."""
    def __init__(self, strategies: list[PricingStrategy]) -> None:
        self.strategies = strategies

    def calculate(self, items: list[LineItem], subtotal: float) -> float:
        """Apply each strategy in sequence, using the output of one as input to the next."""
        current_total = subtotal
        for strategy in self.strategies:
            current_total = strategy.calculate(items, current_total)
        return current_total


class HappyHourDiscount(PricingStrategy):
    """Creative Happy Hour strategy: BOGO on drinks + 25% off food items."""
    def __init__(self, drink_skus: list[str] = None, food_skus: list[str] = None) -> None:
        self.drink_skus = drink_skus or ["BEER", "WINE", "COCKTAIL", "SODA"]
        self.food_skus = food_skus or ["BURGER", "FRIES", "WINGS", "NACHOS", "PIZZA"]

    def calculate(self, items: list[LineItem], subtotal: float) -> float:
        """Apply Happy Hour discounts: BOGO drinks + 25% off food."""
        discount = 0

        # BOGO on drinks - get cheapest drink free for every pair
        drink_items = [item for item in items if item.sku in self.drink_skus]
        for drink_item in drink_items:
            free_drinks = drink_item.qty // 2  # Every 2 drinks, 1 is free
            discount += free_drinks * drink_item.unit_price

        # 25% off all food items
        for item in items:
            if item.sku in self.food_skus:
                food_discount = (item.unit_price * item.qty) * 0.25
                discount += food_discount

        return round(subtotal - discount, 2)


def compute_subtotal(items: list[LineItem]) -> float:
    return round(sum(it.unit_price * it.qty for it in items), 2)
