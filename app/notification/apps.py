from django.apps import AppConfig


class NotificationConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "notification"

    def ready(self):
        from fnb_ordering.models import Order
        from .services import NotificationService

        Order.attach(NotificationService())