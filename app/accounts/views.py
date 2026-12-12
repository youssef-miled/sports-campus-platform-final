from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from .models import Role

from sports_campus.enums import SkillLevel, SportType
from sports_campus.errors import BusinessError

from .login_handlers import RoleHandler
from .services import AuthenticationService


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:home")
    if request.method == "POST":
        try:
            result = AuthenticationService.authenticate(
                request.POST.get("email"), request.POST.get("password"))
        except BusinessError as error:
            messages.error(request, str(error))
            return render(request, "accounts/login.html")
        login(request, result["user"])
        return redirect(result["home_page"])
    return render(request, "accounts/login.html")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("accounts:login")



def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:home")
    choices = {"sports": SportType.choices, "levels": SkillLevel.choices}
    if request.method == "POST":
        try:
            player = AuthenticationService.register_player(
                request.POST.get("name"),
                request.POST.get("email"),
                request.POST.get("phone"),
                request.POST.get("password"),
                request.POST.getlist("sports"),
                request.POST.get("skill_level"),
            )
        except BusinessError as error:
            messages.error(request, str(error))
            return render(request, "accounts/register.html", choices)
        login(request, player)
        messages.success(request, "Welcome! Your account was created.")
        return redirect(RoleHandler.HOME_PAGES[Role.PLAYER])
    return render(request, "accounts/register.html", choices)



def home(request):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    return redirect(RoleHandler.HOME_PAGES.get(request.user.role, "/admin/"))