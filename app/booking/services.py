from django.db import IntegrityError, transaction
from django.utils import timezone

from accounts.services import AuthenticationService
from sports_campus.errors import BusinessError

from .models import Booking, Court, TimeSlot
from .pricing import strategy_for


class BookingService:
    @staticmethod
    def list_courts():
        return Court.objects.filter(is_active=True).order_by("name")

    @staticmethod
    def available_slots(court_id, day):
        try:
            court = Court.objects.get(pk=court_id)
        except Court.DoesNotExist:
            raise BusinessError("Court not found")
        slots = TimeSlot.objects.filter(court=court, date=day).order_by("start_time")
        return [
            {
                "slot": slot,
                "price": court.calculate_rental_price(slot),
                "available": slot.is_available(),
                "pricing": strategy_for(slot).label,
            }
            for slot in slots
        ]

    @staticmethod
    def book(user, slot_id):
        player = AuthenticationService.get_player(user)
        try:
            with transaction.atomic():
                try:
                    slot = (
                        TimeSlot.objects.select_for_update()
                        .select_related("court")
                        .get(pk=slot_id)
                    )
                except TimeSlot.DoesNotExist:
                    raise BusinessError("Slot not found")
                if not slot.is_available():
                    raise BusinessError("Slot already taken")
                booking = Booking.objects.create(player=player, slot=slot)
        except IntegrityError:
            raise BusinessError("Slot already taken")
        return booking

    @staticmethod
    def cancel(user, reference):
        player = AuthenticationService.get_player(user)
        try:
            booking = Booking.objects.select_related("slot").get(reference=reference)
        except Booking.DoesNotExist:
            raise BusinessError("Booking not found")
        if booking.player_id != player.pk:
            raise BusinessError("You can only cancel your own booking")
        if booking.slot.start_datetime <= timezone.now():
            raise BusinessError("You cannot cancel a booking in the past")
        booking.cancel()
        return booking

    @staticmethod
    def my_bookings(user):
        player = AuthenticationService.get_player(user)
        return (
            Booking.objects.filter(player=player)
            .select_related("slot__court")
            .order_by("-slot__date", "-slot__start_time")
        )