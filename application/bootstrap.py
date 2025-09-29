from __future__ import annotations
from domain.pricing import PricingStrategy, NoDiscount, PercentageDiscount, BulkItemDiscount, CompositeStrategy, HappyHourDiscount


def choose_strategy(kind: str, **kwargs) -> PricingStrategy:
    """Create and return the appropriate pricing strategy based on the kind parameter."""
    if kind == "none":
        return NoDiscount()

    elif kind == "percent":
        percent = kwargs.get("percent", 0.0)
        return PercentageDiscount(percent)

    elif kind == "bulk":
        sku = kwargs.get("sku", "")
        threshold = kwargs.get("threshold", 0)
        per_item_off = kwargs.get("per_item_off", 0.0)
        return BulkItemDiscount(sku, threshold, per_item_off)

    elif kind == "composite":
        strategies = []

        # Add percentage discount if specified
        percent = kwargs.get("percent", 0.0)
        if percent > 0:
            strategies.append(PercentageDiscount(percent))

        # Add bulk discount if specified
        sku = kwargs.get("sku", "")
        threshold = kwargs.get("threshold", 0)
        per_item_off = kwargs.get("per_item_off", 0.0)
        if sku and threshold > 0:
            strategies.append(BulkItemDiscount(sku, threshold, per_item_off))

        return CompositeStrategy(strategies)

    elif kind == "happyhour":
        drink_skus = kwargs.get("drink_skus")
        food_skus = kwargs.get("food_skus")
        return HappyHourDiscount(drink_skus, food_skus)

    else:
        raise ValueError(f"Unknown strategy kind: {kind}")
