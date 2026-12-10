from django.urls import path

from . import views

app_name = "fnb"

urlpatterns = [
    path("", views.menu, name="menu"),
    path("my-orders/", views.my_orders, name="my_orders"),
    path("staff/", views.staff_orders, name="staff_orders"),
    path("staff/<int:order_id>/advance/", views.advance_order, name="advance_order"),
]