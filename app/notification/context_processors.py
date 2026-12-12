from .services import NotificationService


def unread_count(request):
    if not request.user.is_authenticated:
        return {}
    return {"unread_count": NotificationService.unread_count(request.user)}