from django.contrib.auth.models import AbstractUser
from django.db import models

from sports_campus.enums import SkillLevel, SportType


class Role(models.TextChoices):
    PLAYER = "PLAYER", "Player"
    ADMINISTRATOR = "ADMINISTRATOR", "Administrator"
    FB_STAFF = "FB_STAFF", "F&B staff"


class User(AbstractUser):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, blank=True)

    def get_initials(self):
        return "".join(word[0].upper() for word in self.name.split())

    @classmethod
    def find_by_email(cls, email):
        return cls.objects.filter(email__iexact=email.strip()).first()

    def __str__(self):
        return self.name



class Player(User):
    sports = models.CharField(max_length=60, default=SportType.PADEL)
    skill_level = models.CharField(max_length=15, choices=SkillLevel.choices,
                                   default=SkillLevel.BEGINNER)
    rating = models.FloatField(default=0.0)
    matches_played = models.PositiveIntegerField(default=0)
    class Meta:
        verbose_name = "player"
        verbose_name_plural = "players"

    def save(self, *args, **kwargs):
        self.role = Role.PLAYER
        super().save(*args, **kwargs)

    def get_primary_sport(self):
        return self.sports.split(",")[0]


class Administrator(User):
    department = models.CharField(max_length=60, blank=True)
    access_level = models.PositiveSmallIntegerField(default=1)
    class Meta:
        verbose_name = "administrator"
        verbose_name_plural = "administrators"

    def save(self, *args, **kwargs):
        self.role = Role.ADMINISTRATOR
        super().save(*args, **kwargs)


class FBStaff(User):
    employee_id = models.CharField(max_length=20, blank=True)
    class Meta:
        verbose_name = "F&B staff member"
        verbose_name_plural = "F&B staff"

    def save(self, *args, **kwargs):
        self.role = Role.FB_STAFF
        super().save(*args, **kwargs)