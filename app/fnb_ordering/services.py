from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from accounts.models import Role
from accounts.services import AuthenticationService
from sports_campus.enums import OrderStatus
from sports_campus.errors import BusinessError

from .models import MenuItem, Order, OrderItem

MIN_MINUTES_BEFORE_PICKUP = 10


class OrderService:
    @staticmethod
    def get_menu():
        return MenuItem.get_available_items()

    @staticmethod
    def place_order(user, quantities, pickup_time):
        player = AuthenticationService.get_player(user)

        # keep only the items with a quantity above 0
        chosen = {item_id: qty for item_id, qty in quantities.items() if qty > 0}
        if not chosen:
            raise BusinessError("Choose at least one item")

        earliest = timezone.now() + timedelta(minutes=MIN_MINUTES_BEFORE_PICKUP)
        if pickup_time < earliest:
            raise BusinessError("Pickup time must be at least 10 minutes from now")

        with transaction.atomic():
            order = Order.objects.create(player=player, pickup_time=pickup_time)
            for item_id, quantity in chosen.items():
                try:
                    menu_item = MenuItem.objects.select_for_update().get(pk=item_id)
                except MenuItem.DoesNotExist:
                    raise BusinessError("Unknown menu item")

                available = menu_item.stock if menu_item.is_available else 0
                if available < quantity:
                    raise BusinessError(f"Only {available} left of {menu_item.name}")

                menu_item.decrease_stock(quantity)
                order_item = OrderItem(
                    menu_item=menu_item,
                    quantity=quantity,
                    unit_price_tnd=menu_item.price_tnd,
                )
                order.add_item(order_item)

        order.notify()
        return order

    @staticmethod
    def my_orders(user):
        player = AuthenticationService.get_player(user)
        return (
            Order.objects.filter(player=player)
            .prefetch_related("items__menu_item")
            .order_by("-pickup_time")
        )

    @staticmethod
    def _check_staff(user):
        if user.role != Role.FB_STAFF:
            raise BusinessError("Only F&B staff can do this")

    @staticmethod
    def staff_queue(user):
        OrderService._check_staff(user)
        return (
            Order.objects.exclude(status=OrderStatus.PICKED_UP)
            .select_related("player")
            .prefetch_related("items__menu_item")
            .order_by("pickup_time")
        )

    @staticmethod
    def advance(user, order_id):
        OrderService._check_staff(user)
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            raise BusinessError("Order not found")
        order.advance_status()
        return order