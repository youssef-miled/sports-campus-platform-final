from sports_campus.errors import BusinessError

from .login_handlers import ActiveAccountHandler, EmailExistsHandler, PasswordHandler, RoleHandler
from .models import Player, User


class AuthenticationService:

    @staticmethod
    def authenticate(email, password):
        chain = EmailExistsHandler()
        chain.set_next(ActiveAccountHandler()).set_next(PasswordHandler()).set_next(RoleHandler())
        return chain.handle({"email": email, "password": password})

    @staticmethod
    def register_player(name, email, phone, password, sports, skill_level):
        name = (name or "").strip()
        email = (email or "").strip().lower()
        password = password or ""

        if not name:
            raise BusinessError("Please enter your name.")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise BusinessError("Please enter a valid email address.")
        if User.find_by_email(email):
            raise BusinessError("An account with this email already exists.")
        if len(password) < 8 or not any(c.isdigit() for c in password) or not any(c.isalpha() for c in password):
            raise BusinessError("The password needs at least 8 characters, with letters and digits.")
        if not sports:
            raise BusinessError("Choose at least one sport.")

        player = Player(username=email, email=email, name=name, phone=phone or "",
                        sports=",".join(sports), skill_level=skill_level)
        player.set_password(password)
        player.save()
        return player

    @staticmethod
    def get_player(user):
        try:
            return Player.objects.get(pk=user.pk)
        except Player.DoesNotExist:
            raise BusinessError("Only players can do this.")