import unittest
from decimal import Decimal
from src.domain import Money, Order, OrderLine, OrderStatus

class TestMoney(unittest.TestCase):
    
    def test_money_addition(self):
        money1 = Money(Decimal("100"))
        money2 = Money(Decimal("50"))
        result = money1 + money2
        self.assertEqual(result, Money(Decimal("150")))

    def test_money_equality(self):
        money1 = Money(Decimal("100"))
        money2 = Money(Decimal("100"))
        self.assertEqual(money1, money2)

    def test_different_currencies_cannot_add(self):
        money1 = Money(Decimal("100"), "RUB")
        money2 = Money(Decimal("50"), "USD")
        with self.assertRaises(ValueError):
            money1 + money2


class TestOrderLine(unittest.TestCase):
    def test_calculate_total(self):
        line = OrderLine("product1", 3, Money(Decimal("50")))
        total = line.calculate_total()
        self.assertEqual(total, Money(Decimal("150")))


class TestOrder(unittest.TestCase):
    def test_create_order(self):
        order = Order(customer_id="customer1")
        self.assertEqual(order.status, OrderStatus.CREATED)
        self.assertEqual(len(order.lines), 0)

    def test_add_line_to_order(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 2, Money(Decimal("100")))
        self.assertEqual(len(order.lines), 1)
        self.assertEqual(order.total, Money(Decimal("200")))

    def test_pay_order(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 1, Money(Decimal("100")))
        order.pay()
        self.assertEqual(order.status, OrderStatus.PAID)

    def test_cannot_pay_empty_order(self):
        order = Order(customer_id="customer1")
        with self.assertRaises(ValueError):
            order.pay()

    def test_cannot_pay_twice(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 1, Money(Decimal("100")))
        order.pay()
        with self.assertRaises(ValueError):
            order.pay()

    def test_cannot_add_line_to_paid_order(self):
        order = Order(customer_id="customer1")
        order.add_line("product1", 1, Money(Decimal("100")))
        order.pay()
        with self.assertRaises(ValueError):
            order.add_line("product2", 1, Money(Decimal("50")))


if __name__ == "__main__":
    unittest.main()
