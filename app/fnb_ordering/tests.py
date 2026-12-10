from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from accounts.models import FBStaff, Player, Role
from sports_campus.enums import FoodCategory, OrderStatus
from sports_campus.errors import BusinessError

from .models import MenuItem, Order, OrderItem
from .observers import OrderObserver
from .services import OrderService


class FakeObserver(OrderObserver):
    """Records every order it is told about."""

    def __init__(self):
        self.received = []

    def update(self, order):
        self.received.append(order)


class OrderTests(TestCase):
    def setUp(self):
        self.player = Player.objects.create_user(
            username="ali", password="pw", role=Role.PLAYER
        )
        self.staff = FBStaff.objects.create_user(
            username="staff", password="pw", role=Role.FB_STAFF
        )
        self.water = MenuItem.objects.create(
            name="Water", price_tnd=1.5, stock=10, category=FoodCategory.DRINK
        )
        self.sandwich = MenuItem.objects.create(
            name="Sandwich", price_tnd=4.0, stock=3, category=FoodCategory.SNACK
        )
        self.pickup = timezone.now() + timedelta(minutes=30)

    def place(self, quantities, pickup=None):
        return OrderService.place_order(self.player, quantities, pickup or self.pickup)

    def test_total_is_correct(self):
        order = self.place({self.water.id: 2, self.sandwich.id: 1})
        self.assertEqual(order.total_tnd, 7.0)  # 2 x 1.5 + 1 x 4.0

    def test_stock_decreases(self):
        self.place({self.water.id: 4})
        self.water.refresh_from_db()
        self.assertEqual(self.water.stock, 6)

    def test_insufficient_stock_cancels_whole_order(self):
        with self.assertRaises(BusinessError) as context:
            self.place({self.water.id: 2, self.sandwich.id: 5})
        self.assertIn("Only 3 left of Sandwich", str(context.exception))
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)
        self.water.refresh_from_db()
        self.assertEqual(self.water.stock, 10)  # stock restored by the rollback

    def test_pickup_time_must_be_at_least_10_minutes_away(self):
        too_soon = timezone.now() + timedelta(minutes=5)
        with self.assertRaises(BusinessError):
            self.place({self.water.id: 1}, pickup=too_soon)
        self.assertEqual(Order.objects.count(), 0)

    def test_empty_order_is_refused(self):
        with self.assertRaises(BusinessError):
            self.place({self.water.id: 0})

    def test_status_advances_in_the_right_order(self):
        order = self.place({self.water.id: 1})
        self.assertEqual(order.get_status(), OrderStatus.PLACED)
        expected = [OrderStatus.IN_PREPARATION, OrderStatus.READY, OrderStatus.PICKED_UP]
        for status in expected:
            order.advance_status()
            self.assertEqual(order.get_status(), status)

    def test_closed_order_cannot_advance(self):
        order = self.place({self.water.id: 1})
        for _ in range(3):
            order.advance_status()
        with self.assertRaises(BusinessError) as context:
            order.advance_status()
        self.assertEqual(str(context.exception), "Order already closed")

    def test_observers_are_notified(self):
        observer = FakeObserver()
        Order.attach(observer)
        self.addCleanup(Order.detach, observer)

        order = self.place({self.water.id: 1})
        self.assertEqual(len(observer.received), 1)  # after place_order
        OrderService.advance(self.staff, order.id)
        self.assertEqual(len(observer.received), 2)  # after advance
        self.assertEqual(observer.received[-1].id, order.id)

    def test_only_staff_can_advance(self):
        order = self.place({self.water.id: 1})
        with self.assertRaises(BusinessError):
            OrderService.advance(self.player, order.id)

    def test_menu_hides_unavailable_and_empty_items(self):
        MenuItem.objects.create(
            name="Juice", price_tnd=2.0, stock=0, category=FoodCategory.DRINK
        )
        MenuItem.objects.create(
            name="Cake", price_tnd=3.0, stock=5, is_available=False,
            category=FoodCategory.SNACK,
        )
        names = [item.name for item in OrderService.get_menu()]
        self.assertEqual(sorted(names), ["Sandwich", "Water"])