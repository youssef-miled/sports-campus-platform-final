from datetime import time, timedelta

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from accounts.models import Player, Role
from sports_campus.enums import BookingStatus, SportType
from sports_campus.errors import BusinessError

from .models import Booking, Court, TimeSlot
from .services import BookingService


class BookingTests(TestCase):
    def setUp(self):
        self.ali = Player.objects.create_user(
            username="ali", password="pw", role=Role.PLAYER
        )
        self.sami = Player.objects.create_user(
            username="sami", password="pw", role=Role.PLAYER
        )
        self.court = Court.objects.create(
            name="Padel 1", sport=SportType.PADEL, price_per_hour=40.0
        )
        self.tomorrow = timezone.localdate() + timedelta(days=1)

    def make_slot(self, hour, minutes=60, day=None):
        return TimeSlot.objects.create(
            court=self.court,
            date=day or self.tomorrow,
            start_time=time(hour, 0),
            duration_minutes=minutes,
        )

    def test_peak_price(self):
        slot = self.make_slot(18)  # 40 x 1.25
        self.assertAlmostEqual(self.court.calculate_rental_price(slot), 50.0)

    def test_off_peak_price(self):
        slot = self.make_slot(10)  # 40 x 0.85
        self.assertAlmostEqual(self.court.calculate_rental_price(slot), 34.0)

    def test_price_depends_on_duration(self):
        slot = self.make_slot(18, minutes=90)  # 40 x 1.5 x 1.25
        self.assertAlmostEqual(self.court.calculate_rental_price(slot), 75.0)

    def test_peak_boundaries(self):
        at_17 = self.make_slot(17)
        at_22 = self.make_slot(22)
        self.assertAlmostEqual(self.court.calculate_rental_price(at_17), 50.0)
        self.assertAlmostEqual(self.court.calculate_rental_price(at_22), 34.0)

    def test_booking_works(self):
        slot = self.make_slot(18)
        booking = BookingService.book(self.ali, slot.id)
        self.assertEqual(booking.status, BookingStatus.CONFIRMED)
        self.assertEqual(len(booking.reference), 8)
        self.assertAlmostEqual(booking.total_price_tnd, 50.0)
        self.assertFalse(slot.is_available())

    def test_second_booking_on_same_slot_is_refused(self):
        slot = self.make_slot(18)
        BookingService.book(self.ali, slot.id)
        with self.assertRaises(BusinessError) as context:
            BookingService.book(self.sami, slot.id)
        self.assertEqual(str(context.exception), "Slot already taken")
        self.assertEqual(Booking.objects.count(), 1)

    def test_database_refuses_two_confirmed_bookings(self):
        slot = self.make_slot(18)
        Booking.objects.create(player=self.ali, slot=slot)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Booking.objects.create(player=self.sami, slot=slot)

    def test_cancelled_booking_frees_the_slot(self):
        slot = self.make_slot(18)
        booking = BookingService.book(self.ali, slot.id)
        BookingService.cancel(self.ali, booking.reference)
        self.assertTrue(slot.is_available())
        new_booking = BookingService.book(self.sami, slot.id)
        self.assertEqual(new_booking.status, BookingStatus.CONFIRMED)

    def test_player_cannot_cancel_someone_elses_booking(self):
        slot = self.make_slot(18)
        booking = BookingService.book(self.ali, slot.id)
        with self.assertRaises(BusinessError):
            BookingService.cancel(self.sami, booking.reference)
        booking.refresh_from_db()
        self.assertEqual(booking.status, BookingStatus.CONFIRMED)

    def test_past_slot_is_not_available_and_cannot_be_cancelled(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        slot = self.make_slot(18, day=yesterday)
        self.assertFalse(slot.is_available())
        booking = Booking.objects.create(player=self.ali, slot=slot)
        with self.assertRaises(BusinessError):
            BookingService.cancel(self.ali, booking.reference)

    def test_available_slots_lists_price_and_availability(self):
        taken = self.make_slot(18)
        free = self.make_slot(10)
        BookingService.book(self.ali, taken.id)
        rows = BookingService.available_slots(self.court.id, self.tomorrow)
        self.assertEqual([row["slot"].id for row in rows], [free.id, taken.id])
        self.assertEqual([row["available"] for row in rows], [True, False])