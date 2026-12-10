import uuid
from datetime import datetime, timedelta

from django.db import models
from django.db.models import Q
from django.utils import timezone

from sports_campus.enums import BookingStatus, SportType
from sports_campus.errors import BusinessError

from .pricing import strategy_for


def generate_reference():
    """Build a unique 8-character reference like 3F9A1C7B."""
    while True:
        reference = uuid.uuid4().hex[:8].upper()
        if not Booking.objects.filter(reference=reference).exists():
            return reference


class Court(models.Model):
    name = models.CharField(max_length=100, unique=True)
    sport = models.CharField(max_length=20, choices=SportType.choices)
    price_per_hour = models.FloatField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    def calculate_rental_price(self, slot):
        return strategy_for(slot).compute_price(self, slot)


class TimeSlot(models.Model):
    court = models.ForeignKey(Court, on_delete=models.CASCADE, related_name="slots")
    date = models.DateField()
    start_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField(default=60)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["court", "date", "start_time"], name="unique_slot_per_court"
            )
        ]

    def __str__(self):
        return f"{self.court.name} {self.date} {self.start_time:%H:%M}"

    @property
    def start_datetime(self):
        return timezone.make_aware(datetime.combine(self.date, self.start_time))

    @property
    def end_datetime(self):
        return self.start_datetime + timedelta(minutes=self.duration_minutes)

    def is_available(self):
        if not self.court.is_active:
            return False
        if self.start_datetime <= timezone.now():
            return False
        return not self.bookings.filter(status=BookingStatus.CONFIRMED).exists()


class Booking(models.Model):
    reference = models.CharField(max_length=8, unique=True, editable=False)
    status = models.CharField(
        max_length=20, choices=BookingStatus.choices, default=BookingStatus.CONFIRMED
    )
    player = models.ForeignKey(
        "accounts.Player", on_delete=models.CASCADE, related_name="bookings"
    )
    slot = models.ForeignKey(
        TimeSlot, on_delete=models.PROTECT, related_name="bookings"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["slot"],
                condition=Q(status=BookingStatus.CONFIRMED),
                name="one_confirmed_booking_per_slot",
            )
        ]

    def __str__(self):
        return self.reference

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = generate_reference()
        super().save(*args, **kwargs)

    @property
    def total_price_tnd(self):
        return self.slot.court.calculate_rental_price(self.slot)

    def cancel(self):
        if self.status == BookingStatus.CANCELLED:
            raise BusinessError("Booking already cancelled")
        self.status = BookingStatus.CANCELLED
        self.save()

    def conflicts_with(self, slot):
        """True if this confirmed booking overlaps the given slot."""
        if self.status != BookingStatus.CONFIRMED:
            return False
        mine = self.slot
        return (
            mine.court_id == slot.court_id
            and mine.start_datetime < slot.end_datetime
            and slot.start_datetime < mine.end_datetime
        )