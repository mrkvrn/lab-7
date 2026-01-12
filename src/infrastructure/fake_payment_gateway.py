from uuid import UUID
from ..application import PaymentGateway
from ..domain import Money

class FakePaymentGateway(PaymentGateway):
    def __init__(self, should_fail: bool = False):
        self.should_fail = should_fail
        self.charged_orders: list[tuple[UUID, Money]] = []

    def charge(self, order_id: UUID, money: Money) -> bool:
        if self.should_fail:
            return False
        
        self.charged_orders.append((order_id, money))
        return True
