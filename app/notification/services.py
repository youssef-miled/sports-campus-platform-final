from fnb_ordering.observers import OrderObserver
from sports_campus.enums import OrderStatus

from .models import Notification


class NotificationService(OrderObserver):
    MESSAGES = {
        OrderStatus.PLACED: "Your order {number} was received.",
        OrderStatus.IN_PREPARATION: "Your order {number} is being prepared.",
        OrderStatus.READY: "Your order {number} is ready for pickup!",
        OrderStatus.PICKED_UP: "Your order {number} was picked up. Enjoy!",
    }

    def update(self, order):
        text = self.MESSAGES[order.status].format(number=order.order_number)
        Notification.objects.create(player=order.player, message=text)

    @staticmethod
    def list_for(user):
        return Notification.objects.filter(player__pk=user.pk)

    @staticmethod
    def unread_count(user):
        return Notification.objects.filter(player__pk=user.pk, is_read=False).count()

    @staticmethod
    def mark_all_read(user):
        for notification in Notification.objects.filter(player__pk=user.pk, is_read=False):
            notification.mark_as_read()