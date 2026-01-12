from uuid import UUID
from ..application import OrderRepository
from ..domain import Order


class InMemoryOrderRepository(OrderRepository):
    def __init__(self):
        self._orders: dict[UUID, Order] = {}

    def get_by_id(self, order_id: UUID) -> Order:
        if order_id not in self._orders:
            raise ValueError(f"Заказ {order_id} не найден")
        return self._orders[order_id]

    def save(self, order: Order) -> None:
        self._orders[order.id] = order
