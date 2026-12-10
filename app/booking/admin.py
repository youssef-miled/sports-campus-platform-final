from django.contrib import admin

from .models import Court, TimeSlot


@admin.register(Court)
class CourtAdmin(admin.ModelAdmin):
    list_display = ("name", "sport", "price_per_hour", "is_active")
    list_filter = ("sport", "is_active")
    search_fields = ("name",)


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ("court", "date", "start_time", "duration_minutes")
    list_filter = ("court", "date")