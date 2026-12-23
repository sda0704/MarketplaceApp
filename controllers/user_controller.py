from base_controller import BaseController
from decorators import route
from models import user as user_model
import sessions

from constants import _303
from response import Response

class UserController(BaseController):
    def registration_page(self, message="", username=""):
        env = {
            "message": message,
            "username": username,
        }

        content = self.render("register.html", env)
        page = self.build_page("Регистрация", content)
        return self.html(page)

    @route("/register", method="GET")
    def show_form(self):
        return self.registration_page()

    @route("/register", method="POST")
    def register(self):
        username = self.request.post("username", "").strip()
        password = self.request.post("password", "")

        if not username or not password.strip():
            return self.registration_page(
                "Заполни логин и пароль.",
                username,
            )

        if not user_model.create(username, password):
            return self.registration_page(
                "Этот логин уже занят.",
                username,
            )

        return self.registration_page("Пользователь зарегистрирован.")
    
    def login_page(self, message="", username=""):
        env = {
            "message": message,
            "username": username,
        }

        content = self.render("login.html", env)
        page = self.build_page("Вход", content)
        return self.html(page)

    @route("/login", method="GET")
    def show_login_form(self):
        return self.login_page()

    @route("/login", method="POST")
    def login(self):
        username = self.request.post("username", "").strip()
        password = self.request.post("password", "")

        if not username or not password.strip():
            return self.login_page("Заполни логин и пароль.", username)

        if not user_model.check_credentials(username, password):
            return self.login_page("Неверный логин или пароль.", username)

        sessions.end_session(self.request)
        token = sessions.create_session(username)

        return Response(
            status=_303,
            headers=[
                ("Location", "/products"),
                (
                    "Set-Cookie",
                    f"{sessions.COOKIE_NAME}={token}; "
                    "Path=/; HttpOnly; SameSite=Lax",
                ),
            ],
        )
        
    @route("/logout", method="POST")
    def logout(self):
        sessions.end_session(self.request)

        return Response(
            status=_303,
            headers=[
                ("Location", "/products"),
                (
                    "Set-Cookie",
                    f"{sessions.COOKIE_NAME}=; "
                    "Path=/; Max-Age=0; HttpOnly; SameSite=Lax",
                ),
            ],
        )