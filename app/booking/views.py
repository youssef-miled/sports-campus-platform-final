from datetime import date as date_type
from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import Role
from sports_campus.errors import BusinessError

from .services import BookingService


def _read_day(raw):
    try:
        day = parse_date(raw)
    except ValueError:
        day = None
    return day or timezone.localdate()


@role_required(Role.PLAYER)
def slots(request):
    courts = BookingService.list_courts()
    day = _read_day(request.GET.get("date", ""))
    court_id = request.GET.get("court", "")
    selected_court = None
    rows = []
    if court_id.isdigit():
        selected_court = int(court_id)
        try:
            rows = BookingService.available_slots(selected_court, day)
        except BusinessError as error:
            messages.error(request, str(error))
    context = {
        "courts": courts,
        "rows": rows,
        "day": day.isoformat(),
        "selected_court": selected_court,
    }
    return render(request, "booking/slots.html", context)


@require_POST
@role_required(Role.PLAYER)
def book_slot(request, slot_id):
    try:
        booking = BookingService.book(request.user, slot_id)
    except BusinessError as error:
        messages.error(request, str(error))
        query = urlencode(
            {
                "court": request.POST.get("court", ""),
                "date": request.POST.get("date", ""),
            }
        )
        return redirect(f"{reverse('booking:slots')}?{query}")
    messages.success(
        request,
        f"Booking {booking.reference} confirmed. "
        f"Price: {booking.total_price_tnd:.2f} TND.",
    )
    return redirect("booking:my_bookings")


@role_required(Role.PLAYER)
def my_bookings(request):
    bookings = BookingService.my_bookings(request.user)
    return render(request, "booking/my_bookings.html", {"bookings": bookings})


@require_POST
@role_required(Role.PLAYER)
def cancel_booking(request, reference):
    try:
        booking = BookingService.cancel(request.user, reference)
        messages.success(request, f"Booking {booking.reference} cancelled.")
    except BusinessError as error:
        messages.error(request, str(error))
    return redirect("booking:my_bookings")