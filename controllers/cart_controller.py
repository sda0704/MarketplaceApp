import sessions

from base_controller import BaseController
from constants import _303, _400, _404
from decorators import route
from models import cart as cart_model
from models import product as product_model
from models import user as user_model
from response import Response


class CartController(BaseController):
    def get_user(self):
        """Получает пользователя по текущей сессии."""
        username = sessions.get_username(self.request)

        if username is None:
            return None

        return user_model.get_by_username(username)

    def redirect(self, path):
        """Перенаправляет браузер на другую страницу."""
        return Response(
            status=_303,
            headers=[("Location", path)],
        )

    def read_number(self, name, maximum=9223372036854775807):
        """Получает положительное целое число из формы."""
        value = self.request.post(name, "").strip()

        if not value.isascii() or not value.isdigit():
            return None

        if len(value) > 19:
            return None

        number = int(value)

        if number < 1 or number > maximum:
            return None

        return number

    @route("/cart", method="GET")
    def index(self):
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        data = self.get_cart_data(user["id"])

        message = ""

        if not data["items"]:
            message = "Корзина пока пустая."

        env = {
            "items": data["items"],
            "total": data["total"],
            "message": message,
        }

        content = self.render("cart.html", env)
        page = self.build_page("Корзина", content)

        return self.html(page)

    @route("/cart/add", method="POST")
    def add(self):
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        product_id = self.read_number("product_id")

        if product_id is None:
            return self.html(
                "<h1>Неверный ID товара</h1>",
                status=_400,
            )

        product = product_model.get_by_id(product_id)

        if product is None:
            return self.html(
                "<h1>Товар не найден</h1>",
                status=_404,
            )

        cart_model.add(user["id"], product_id)

        return self.cart_result(user["id"])

    @route("/cart/update", method="POST")
    def update(self):
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        product_id = self.read_number("product_id")
        quantity = self.read_number("quantity", maximum=999)

        if product_id is None or quantity is None:
            return self.html(
                "<h1>Укажи количество от 1 до 999</h1>",
                status=_400,
            )

        cart_model.update_quantity(
            user["id"],
            product_id,
            quantity,
        )

        return self.cart_result(user["id"])

    @route("/cart/remove", method="POST")
    def remove(self):
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        product_id = self.read_number("product_id")

        if product_id is None:
            return self.html(
                "<h1>Неверный ID товара</h1>",
                status=_400,
            )

        cart_model.remove(user["id"], product_id)

        return self.cart_result(user["id"])
    
    def get_cart_data(self, user_id):
        """Получает товары, общую сумму и количество."""
        rows = cart_model.get_all(user_id)

        items = []
        total = 0
        count = 0

        for row in rows:
            item = dict(row)

            line_total = item["price"] * item["quantity"]
            total += line_total
            count += item["quantity"]

            item["price"] = f'{item["price"]:.2f}'
            item["line_total"] = f"{line_total:.2f}"

            items.append(item)

        return {
            "items": items,
            "total": f"{total:.2f}",
            "count": count,
        }

    def cart_result(self, user_id):
        """Возвращает JSON для JavaScript или переход для формы."""
        accept = self.request.environ.get("HTTP_ACCEPT", "")

        if "application/json" in accept:
            return self.json(self.get_cart_data(user_id))

        return self.redirect("/cart")