import sessions

from base_controller import BaseController
from constants import _200, _303, _400, _404
from decorators import route
from models import cart as cart_model
from models import order as order_model
from models import user as user_model
from response import Response


class OrderController(BaseController):
    def get_user(self):
        """Получает текущего пользователя."""
        username = sessions.get_username(self.request)

        if username is None:
            return None

        return user_model.get_by_username(username)

    def redirect(self, path):
        """Перенаправляет браузер."""
        return Response(
            status=_303,
            headers=[("Location", path)],
        )

    def show_form(
        self,
        user_id,
        message="",
        customer_name="",
        phone="",
        address="",
        status=_200,
    ):
        """Показывает форму и состав заказа."""
        rows = cart_model.get_all(user_id)

        if not rows:
            return self.redirect("/cart")

        items = []
        total_cents = 0

        for row in rows:
            price_cents = round(row["price"] * 100)
            line_total_cents = price_cents * row["quantity"]
            total_cents += line_total_cents

            items.append({
                "name": row["name"],
                "quantity": row["quantity"],
                "line_total": f"{line_total_cents / 100:.2f}",
            })

        env = {
            "items": items,
            "total": f"{total_cents / 100:.2f}",
            "message": message,
            "customer_name": customer_name,
            "phone": phone,
            "address": address,
        }

        content = self.render("checkout.html", env)
        page = self.build_page("Оформление заказа", content)

        return self.html(page, status=status)

    @route("/checkout", method="GET")
    def checkout(self):
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        return self.show_form(user["id"])

    @route("/checkout", method="POST")
    def create(self):
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        customer_name = self.request.post(
            "customer_name", ""
        ).strip()

        phone = self.request.post("phone", "").strip()
        address = self.request.post("address", "").strip()

        message = ""

        if not customer_name or not phone or not address:
            message = "Заполни все поля."

        elif (
            len(customer_name) > 100
            or len(phone) > 30
            or len(address) > 300
        ):
            message = "Слишком длинное значение в одном из полей."

        if message:
            return self.show_form(
                user["id"],
                message=message,
                customer_name=customer_name,
                phone=phone,
                address=address,
                status=_400,
            )

        order_id = order_model.create(
            user["id"],
            customer_name,
            phone,
            address,
        )

        if order_id is None:
            return self.redirect("/cart")

        return self.redirect(
            "/order/success?id=" + str(order_id)
        )

    @route("/order/success", method="GET")
    def success(self):
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        order_id = self.request.get("id", "")

        if (
            not order_id.isascii()
            or not order_id.isdigit()
            or len(order_id) > 19
        ):
            return self.html(
                "<h1>Заказ не найден</h1>",
                status=_404,
            )

        order_id = int(order_id)

        if order_id < 1 or order_id > 9223372036854775807:
            return self.html(
                "<h1>Заказ не найден</h1>",
                status=_404,
            )

        order = order_model.get_by_id(
            order_id,
            user["id"],
        )

        if order is None:
            return self.html(
                "<h1>Заказ не найден</h1>",
                status=_404,
            )

        env = {
            "order_id": order["id"],
            "customer_name": order["customer_name"],
            "phone": order["phone"],
            "address": order["address"],
            "total": f'{order["total_cents"] / 100:.2f}',
        }

        content = self.render("order_success.html", env)
        page = self.build_page("Заказ оформлен", content)

        return self.html(page)
    
    
    @route("/orders", method="GET")
    def history(self):
        """Показывает историю заказов."""
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        rows = order_model.get_all(user["id"])

        orders = []

        for row in rows:
            orders.append({
                "id": row["id"],
                "created_at": row["created_at"],
                "total": f'{row["total_cents"] / 100:.2f}',
            })

        message = ""

        if not orders:
            message = "У вас пока нет заказов."

        env = {
            "orders": orders,
            "message": message,
        }

        content = self.render("orders.html", env)
        page = self.build_page("Мои заказы", content)

        return self.html(page)

    @route("/order", method="GET")
    def detail(self):
        """Показывает данные и состав заказа."""
        user = self.get_user()

        if user is None:
            return self.redirect("/login")

        order_id = self.request.get("id", "")

        if (
            not order_id.isascii()
            or not order_id.isdigit()
            or len(order_id) > 19
        ):
            return self.html(
                "<h1>Заказ не найден</h1>",
                status=_404,
            )

        order_id = int(order_id)

        if order_id < 1 or order_id > 9223372036854775807:
            return self.html(
                "<h1>Заказ не найден</h1>",
                status=_404,
            )

        order = order_model.get_by_id(
            order_id,
            user["id"],
        )

        if order is None:
            return self.html(
                "<h1>Заказ не найден</h1>",
                status=_404,
            )

        rows = order_model.get_items(
            order_id,
            user["id"],
        )

        items = []

        for row in rows:
            line_total_cents = (
                row["price_cents"] * row["quantity"]
            )

            items.append({
                "name": row["product_name"],
                "price": f'{row["price_cents"] / 100:.2f}',
                "quantity": row["quantity"],
                "line_total": f"{line_total_cents / 100:.2f}",
            })

        env = {
            "order_id": order["id"],
            "created_at": order["created_at"],
            "customer_name": order["customer_name"],
            "phone": order["phone"],
            "address": order["address"],
            "total": f'{order["total_cents"] / 100:.2f}',
            "items": items,
        }

        content = self.render("order_detail.html", env)
        page = self.build_page(
            "Заказ №" + str(order_id),
            content,
        )

        return self.html(page)