from uuid import UUID

from ..domain import Order
from .order_repository import OrderRepository
from .payment_gateway import PaymentGateway


class PayOrderUseCase:
    def __init__(self, repository: OrderRepository, gateway: PaymentGateway):
        self.repository = repository
        self.gateway = gateway

    def execute(self, order_id: UUID) -> bool:
        order = self.repository.get_by_id(order_id)
        order.pay()
        payment_successful = self.gateway.charge(order.id, order.total)
        if payment_successful:
            self.repository.save(order)
            return True
        else:
            order.status = order.status.__class__.CREATED
            return False
