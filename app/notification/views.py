from django.shortcuts import render

from accounts.decorators import role_required
from accounts.models import Role

from .services import NotificationService


@role_required(Role.PLAYER)
def notification_list(request):
    notifications = list(NotificationService.list_for(request.user))
    NotificationService.mark_all_read(request.user)
    return render(request, "notification/list.html", {"notifications": notifications})