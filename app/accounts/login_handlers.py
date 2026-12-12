from abc import ABC

from sports_campus.errors import BusinessError

from .models import Role, User


class LoginHandler(ABC):
    """Abstract handler of the chain (like LoginHandler in the course, slide 60)."""

    def __init__(self):
        self.next_handler = None

    def set_next(self, handler):
        self.next_handler = handler
        return handler

    def handle(self, request):
        if self.next_handler:
            return self.next_handler.handle(request)
        return request


class EmailExistsHandler(LoginHandler):
    """Checkpoint 1: does an account with this email exist?"""

    def handle(self, request):
        user = User.find_by_email(request["email"] or "")
        if user is None:
            raise BusinessError("Invalid email or password")
        request["user"] = user
        return super().handle(request)


class ActiveAccountHandler(LoginHandler):
    """Checkpoint 2: is the account active?"""

    def handle(self, request):
        if not request["user"].is_active:
            raise BusinessError("Invalid email or password")
        return super().handle(request)


class PasswordHandler(LoginHandler):
    """Checkpoint 3: is the password right? (compares hashes, never clear text)"""

    def handle(self, request):
        if not request["user"].check_password(request["password"] or ""):
            raise BusinessError("Invalid email or password")
        return super().handle(request)


class RoleHandler(LoginHandler):
    """Checkpoint 4, like AdminCheck in the course: grants the privileges of the role."""

    HOME_PAGES = {
        Role.PLAYER: "/booking/",
        Role.FB_STAFF: "/orders/staff/",
        Role.ADMINISTRATOR: "/admin/",
    }

    def handle(self, request):
        request["home_page"] = self.HOME_PAGES.get(request["user"].role, "/admin/")
        return super().handle(request)