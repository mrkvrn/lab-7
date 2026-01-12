from dataclasses import dataclass
from .money import Money


@dataclass(frozen=True)
class OrderLine:
    product_id: str
    quantity: int
    unit_price: Money

    def calculate_total(self) -> Money:
        return Money(self.unit_price.amount * self.quantity, self.unit_price.currency)
