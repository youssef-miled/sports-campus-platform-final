from django.db import models


class SportType(models.TextChoices):
    PADEL = "PADEL", "Padel"
    FOOTBALL = "FOOTBALL", "Football"


class SkillLevel(models.TextChoices):
    BEGINNER = "BEGINNER", "Beginner"
    INTERMEDIATE = "INTERMEDIATE", "Intermediate"
    ADVANCED = "ADVANCED", "Advanced"


class BookingStatus(models.TextChoices):
    CONFIRMED = "CONFIRMED", "Confirmed"
    CANCELLED = "CANCELLED", "Cancelled"


class OrderStatus(models.TextChoices):
    PLACED = "PLACED", "Placed"
    IN_PREPARATION = "IN_PREPARATION", "In preparation"
    READY = "READY", "Ready"
    PICKED_UP = "PICKED_UP", "Picked up"


class FoodCategory(models.TextChoices):
    DRINK = "DRINK", "Drink"
    SNACK = "SNACK", "Snack"
    MEAL = "MEAL", "Meal"