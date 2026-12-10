from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import Role
from sports_campus.errors import BusinessError

from .services import OrderService


def _read_quantities(post):
    """Turn the form fields qty_<id> into {item_id: quantity}."""
    quantities = {}
    for key, value in post.items():
        if key.startswith("qty_") and value.strip():
            try:
                quantities[int(key[4:])] = int(value)
            except ValueError:
                raise BusinessError("Quantities must be whole numbers")
    return quantities


def _read_pickup_time(raw):
    try:
        pickup_time = parse_datetime(raw)
    except ValueError:
        pickup_time = None
    if pickup_time is None:
        raise BusinessError("Invalid pickup time")
    if timezone.is_naive(pickup_time):
        pickup_time = timezone.make_aware(pickup_time)
    return pickup_time


@role_required(Role.PLAYER)
def menu(request):
    if request.method == "POST":
        try:
            quantities = _read_quantities(request.POST)
            pickup_time = _read_pickup_time(request.POST.get("pickup_time", ""))
            order = OrderService.place_order(request.user, quantities, pickup_time)
        except BusinessError as error:
            messages.error(request, str(error))
        else:
            messages.success(
                request,
                f"Order {order.order_number} placed. "
                f"Total: {order.total_tnd:.2f} TND. "
                f"Status: {order.get_status_display()}.",
            )
            return redirect("fnb:my_orders")
    return render(request, "fnb_ordering/menu.html", {"items": OrderService.get_menu()})


@role_required(Role.PLAYER)
def my_orders(request):
    orders = OrderService.my_orders(request.user)
    return render(request, "fnb_ordering/my_orders.html", {"orders": orders})


@role_required(Role.FB_STAFF)
def staff_orders(request):
    orders = OrderService.staff_queue(request.user)
    return render(request, "fnb_ordering/staff_orders.html", {"orders": orders})


@require_POST
@role_required(Role.FB_STAFF)
def advance_order(request, order_id):
    try:
        order = OrderService.advance(request.user, order_id)
        messages.success(
            request, f"Order {order.order_number} is now {order.get_status_display()}."
        )
    except BusinessError as error:
        messages.error(request, str(error))
    return redirect("fnb:staff_orders")