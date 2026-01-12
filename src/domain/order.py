from dataclasses import dataclass, field
from typing import List
from uuid import UUID, uuid4

from .money import Money
from .order_line import OrderLine
from .order_status import OrderStatus


@dataclass
class Order:
    id: UUID = field(default_factory=uuid4)
    customer_id: str = ""
    lines: List[OrderLine] = field(default_factory=list)
    status: OrderStatus = field(default=OrderStatus.CREATED)

    @property
    def total(self) -> Money:
        if not self.lines:
            return Money(0)
        result = self.lines[0].calculate_total()
        for line in self.lines[1:]:
            result = result + line.calculate_total()
        return result

    def add_line(self, product_id: str, quantity: int, unit_price: Money) -> None:
        if self.status == OrderStatus.PAID:
            raise ValueError("Нельзя менять оплаченный заказ")
        self.lines.append(OrderLine(product_id, quantity, unit_price))

    def pay(self) -> None:
        if not self.lines:
            raise ValueError("Нельзя оплатить пустой заказ")
        if self.status == OrderStatus.PAID:
            raise ValueError("Заказ уже оплачен")
        self.status = OrderStatus.PAID
