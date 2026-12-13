from datetime import time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Administrator, FBStaff, Player, User
from booking.models import Court, TimeSlot
from fnb_ordering.models import MenuItem
from sports_campus.enums import FoodCategory, SkillLevel, SportType

COURTS = [
    ("Padel 1", SportType.PADEL, 80),
    ("Padel 2", SportType.PADEL, 80),
    ("Padel 3", SportType.PADEL, 80),
    ("Football 6-a-side 1", SportType.FOOTBALL, 100),
    ("Football 6-a-side 2", SportType.FOOTBALL, 100),
    ("Football 7-a-side 1", SportType.FOOTBALL, 110),
]

SLOT_HOURS = [10, 12, 15, 17, 19, 21, 23]  

MENU = [
    ("Espresso", FoodCategory.DRINK, 5.0, "menu/espresso.jpg"),
    ("Fresh orange juice", FoodCategory.DRINK, 7.0, "menu/orange-juice.jpg"),
    ("Matcha", FoodCategory.DRINK, 17.0, "menu/matcha.jpg"),
    ("Protein bar", FoodCategory.SNACK, 3.0, "menu/protein-bar.jpg"),
    ("Granola bowl", FoodCategory.SNACK, 11.0, "menu/granola-bowl.jpg"),
    ("Tuna sandwich", FoodCategory.MEAL, 7.0, "menu/tuna-sandwich.jpg"),
    ("Chicken panini", FoodCategory.MEAL, 11.0, "menu/chicken-panini.jpg"),
]


class Command(BaseCommand):
    help = "Fill the database with demo data."

    def handle(self, *args, **options):
        self.create_users()
        self.create_courts_and_slots()
        self.create_menu()
        self.stdout.write(self.style.SUCCESS("Demo data ready."))

    def create_user(self, model, email, name, password, **extra):
        if User.find_by_email(email):
            return
        user = model(username=email, email=email, name=name, **extra)
        user.set_password(password)
        user.save()

    def create_users(self):
        self.create_user(Player, "ali@campus.tn", "Ali Ben Salah", "Player123",
                         sports="PADEL,FOOTBALL", skill_level=SkillLevel.INTERMEDIATE)
        self.create_user(FBStaff, "staff@campus.tn", "Sami Trabelsi", "Staff1234",
                         employee_id="FB-001")
        self.create_user(Administrator, "admin@campus.tn", "Amira Gharbi", "Admin1234",
                         department="Management", is_staff=True, is_superuser=True)

    def create_courts_and_slots(self):
        today = timezone.localdate()
        for name, sport, price in COURTS:
            court, _ = Court.objects.get_or_create(
                name=name, defaults={"sport": sport, "price_per_hour": price})
            for day in range(7):
                for hour in SLOT_HOURS:
                    TimeSlot.objects.get_or_create(
                        court=court, date=today + timedelta(days=day), start_time=time(hour, 0))

    def create_menu(self):
        for name, category, price, photo in MENU:
            MenuItem.objects.get_or_create(
                name=name, defaults={"category": category, "price_tnd": price, "stock": 50, "photo": photo})
