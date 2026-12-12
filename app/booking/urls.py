from django.urls import path

from . import views

app_name = "booking"

urlpatterns = [
    path("", views.slots, name="slots"),
    path("book/<int:slot_id>/", views.book_slot, name="book_slot"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("cancel/<str:reference>/", views.cancel_booking, name="cancel_booking"),
]