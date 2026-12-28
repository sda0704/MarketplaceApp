from base_controller import BaseController
from decorators import route
from models import category as category_model


class HomeController(BaseController):
    """Отвечает за главную страницу и страницу «О нас»."""

    @route("/", method="GET")
    def index(self):
        """Показывает главную страницу с категориями."""
        env = {
            "categories": category_model.get_all(),
        }

        content = self.render("home.html", env)
        page = self.build_page("Главная", content)

        return self.html(page)

    @route("/about", method="GET")
    def about(self):
        """Показывает информацию о магазине."""
        content = self.render("about.html")
        page = self.build_page("О нас", content)

        return self.html(page)