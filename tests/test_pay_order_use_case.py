import unittest
from decimal import Decimal
from uuid import uuid4

from src.application import PayOrderUseCase
from src.domain import Money, Order, OrderStatus
from src.infrastructure import FakePaymentGateway, InMemoryOrderRepository


class TestPayOrderUseCase(unittest.TestCase):
    def setUp(self):
        self.repository = InMemoryOrderRepository()
        self.gateway = FakePaymentGateway()
        self.use_case = PayOrderUseCase(self.repository, self.gateway)

    def test_successful_payment(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 2, Money(Decimal("100")))
        order.add_line("product2", 1, Money(Decimal("50")))
        self.repository.save(order)

        result = self.use_case.execute(order.id)

        self.assertTrue(result)
        saved_order = self.repository.get_by_id(order.id)
        self.assertEqual(saved_order.status, OrderStatus.PAID)
        self.assertEqual(len(self.gateway.charged_orders), 1)
        self.assertEqual(self.gateway.charged_orders[0][0], order.id)

    def test_payment_failed(self):
        gateway = FakePaymentGateway(should_fail=True)
        use_case = PayOrderUseCase(self.repository, gateway)
        order = Order(customer_id="customer1")
        order.add_line("product1", 1, Money(Decimal("100")))
        self.repository.save(order)

        result = use_case.execute(order.id)

        self.assertFalse(result)
        saved_order = self.repository.get_by_id(order.id)
        self.assertEqual(saved_order.status, OrderStatus.CREATED)

    def test_cannot_pay_empty_order(self):
        order = Order(customer_id="customer1")
        self.repository.save(order)

        with self.assertRaises(ValueError) as context:
            self.use_case.execute(order.id)
        self.assertIn("пустой заказ", str(context.exception))

    def test_cannot_pay_twice(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 1, Money(Decimal("100")))
        order.pay()
        self.repository.save(order)

        with self.assertRaises(ValueError) as context:
            self.use_case.execute(order.id)
        self.assertIn("уже оплачен", str(context.exception))

    def test_cannot_modify_paid_order(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 1, Money(Decimal("100")))
        order.pay()
        with self.assertRaises(ValueError) as context:
            order.add_line("product2", 1, Money(Decimal("50")))
        self.assertIn("оплаченный заказ", str(context.exception))

    def test_total_equals_sum_of_lines(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 2, Money(Decimal("100")))
        order.add_line("product2", 3, Money(Decimal("50")))
        order.add_line("product3", 1, Money(Decimal("75")))
        expected_total = Money(Decimal("100") * 2 + Decimal("50") * 3 + Decimal("75"))
        self.assertEqual(order.total, expected_total)

    def test_total_is_zero_for_empty_order(self):
        order = Order(customer_id="customer1")
        self.assertEqual(order.total, Money(Decimal("0")))


if __name__ == "__main__":
    unittest.main()
