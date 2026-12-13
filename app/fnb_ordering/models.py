import uuid

from django.db import models

from sports_campus.enums import FoodCategory, OrderStatus
from sports_campus.errors import BusinessError


def generate_order_number():
    """Build a unique number like ORD-1A2B3C."""
    while True:
        number = "ORD-" + uuid.uuid4().hex[:6].upper()
        if not Order.objects.filter(order_number=number).exists():
            return number


class MenuItem(models.Model):
    name = models.CharField(max_length=100)
    price_tnd = models.FloatField()
    stock = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)
    category = models.CharField(max_length=20, choices=FoodCategory.choices)
    photo = models.CharField(
        max_length=100, blank=True,
        help_text='Photo file in static/img/, for example "menu/espresso.jpg". Leave empty to use the category photo.',
    )

    def __str__(self):
        return self.name

    @staticmethod
    def get_available_items():
        return MenuItem.objects.filter(is_available=True, stock__gt=0)

    def decrease_stock(self, quantity):
        self.stock -= quantity
        self.save()


class Order(models.Model):
    # The statuses in order, used by advance_status()
    STATUS_FLOW = [
        OrderStatus.PLACED,
        OrderStatus.IN_PREPARATION,
        OrderStatus.READY,
        OrderStatus.PICKED_UP,
    ]

    # Observer pattern: one list shared by all orders
    _observers = []

    order_number = models.CharField(max_length=12, unique=True, editable=False)
    status = models.CharField(
        max_length=20, choices=OrderStatus.choices, default=OrderStatus.PLACED
    )
    pickup_time = models.DateTimeField()
    player = models.ForeignKey(
        "accounts.Player", on_delete=models.CASCADE, related_name="orders"
    )

    def __str__(self):
        return self.order_number

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = generate_order_number()
        super().save(*args, **kwargs)

    # ---- Observer pattern (subject side) ----
    @classmethod
    def attach(cls, observer):
        cls._observers.append(observer)

    @classmethod
    def detach(cls, observer):
        cls._observers.remove(observer)

    def notify(self):
        for observer in Order._observers:
            observer.update(self)

    # ---- Items and total ----
    def add_item(self, item):
        item.order = self
        item.save()

    def compute_total(self):
        return sum((item.subtotal() for item in self.items.all()), 0.0)

    @property
    def total_tnd(self):
        return self.compute_total()

    # ---- Status ----
    def get_status(self):
        return self.status

    def advance_status(self):
        if self.status == OrderStatus.PICKED_UP:
            raise BusinessError("Order already closed")
        position = self.STATUS_FLOW.index(self.status)
        self.status = self.STATUS_FLOW[position + 1]
        self.save()
        self.notify()


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price_tnd = models.FloatField()

    def subtotal(self):
        return self.quantity * self.unit_price_tnd