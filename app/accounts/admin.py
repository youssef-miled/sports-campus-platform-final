from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Administrator, FBStaff, Player, User


class CampusUserAdmin(UserAdmin):
    list_display = ("email", "name", "role", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Campus profile", {"fields": ("name", "phone", "role")}),
    )


class PlayerAdmin(UserAdmin):
    list_display = ("email", "name", "sports", "skill_level")
    fieldsets = UserAdmin.fieldsets + (
        ("Player profile", {"fields": ("name", "phone", "sports", "skill_level",
                                       "rating", "matches_played")}),
    )


class AdministratorAdmin(UserAdmin):
    list_display = ("email", "name", "department", "access_level")
    fieldsets = UserAdmin.fieldsets + (
        ("Administrator profile", {"fields": ("name", "phone", "department", "access_level")}),
    )


class FBStaffAdmin(UserAdmin):
    list_display = ("email", "name", "employee_id")
    fieldsets = UserAdmin.fieldsets + (
        ("F&B staff profile", {"fields": ("name", "phone", "employee_id")}),
    )


admin.site.register(User, CampusUserAdmin)
admin.site.register(Player, PlayerAdmin)
admin.site.register(Administrator, AdministratorAdmin)
admin.site.register(FBStaff, FBStaffAdmin)