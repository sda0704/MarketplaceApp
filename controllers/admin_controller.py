from pathlib import Path

import sessions

from base_controller import BaseController
from constants import _200, _303, _400, _403, _404
from decorators import route
from models import category as category_model
from models import product as product_model
from models import user as user_model
from response import Response


class AdminController(BaseController):
    def redirect(self):
        """Перенаправляет к списку товаров."""
        return Response(
            status=_303,
            headers=[("Location", "/admin/products")],
        )

    def check_access(self):
        """Возвращает ответ с ошибкой, если доступ запрещён."""
        username = sessions.get_username(self.request)

        if username is None:
            return Response(
                status=_303,
                headers=[("Location", "/login")],
            )

        user = user_model.get_by_username(username)

        if user is None or not user["is_admin"]:
            page = self.build_page(
                "Доступ запрещён",
                "<h1>Доступ только для администратора</h1>",
            )

            return self.html(page, status=_403)

        return None

    def read_id(self, value):
        """Проверяет ID перед передачей в SQLite."""
        if (
            not value.isascii()
            or not value.isdigit()
            or len(value) > 19
        ):
            return None

        number = int(value)

        if number < 1 or number > 9223372036854775807:
            return None

        return number

    def show_form(self, data, message="", status=_200):
        """Показывает форму товара."""
        categories = []

        for row in category_model.get_all():
            selected = ""

            if str(row["id"]) == str(data["category_id"]):
                selected = "selected"

            categories.append({
                "id": row["id"],
                "name": row["name"],
                "selected": selected,
            })

        title = "Добавление товара"

        if data["id"]:
            title = "Редактирование товара"

        env = {
            "title": title,
            "product": data,
            "categories": categories,
            "message": message,
        }

        content = self.render("admin_product_form.html", env)
        page = self.build_page(title, content)

        return self.html(page, status=status)

    @route("/admin/products", method="GET")
    def index(self):
        denied = self.check_access()

        if denied is not None:
            return denied

        env = {
            "products": product_model.get_all(),
        }

        content = self.render("admin_products.html", env)
        page = self.build_page("Управление товарами", content)

        return self.html(page)

    @route("/admin/products/form", method="GET")
    def form(self):
        denied = self.check_access()

        if denied is not None:
            return denied

        value = self.request.get("id")

        if value is None:
            data = {
                "id": "",
                "name": "",
                "description": "",
                "price": "",
                "category_id": "",
                "image_path": "/static/images/no-image.svg",
            }

            return self.show_form(data)

        product_id = self.read_id(value)

        if product_id is None:
            return self.html(
                "<h1>Товар не найден</h1>",
                status=_404,
            )

        product = product_model.get_by_id(product_id)

        if product is None:
            return self.html(
                "<h1>Товар не найден</h1>",
                status=_404,
            )

        data = dict(product)
        data["description"] = data["description"] or ""

        return self.show_form(data)

    @route("/admin/products/save", method="POST")
    def save(self):
        denied = self.check_access()

        if denied is not None:
            return denied

        data = {
            "id": self.request.post("id", "").strip(),
            "name": self.request.post("name", "").strip(),
            "description": self.request.post(
                "description", ""
            ).strip(),
            "price": self.request.post("price", "").strip(),
            "category_id": self.request.post(
                "category_id", ""
            ).strip(),
            "image_path": self.request.post(
                "image_path", ""
            ).strip(),
        }

        product_id = None

        if data["id"]:
            product_id = self.read_id(data["id"])

            if (
                product_id is None
                or product_model.get_by_id(product_id) is None
            ):
                return self.html(
                    "<h1>Товар не найден</h1>",
                    status=_404,
                )

        if not data["name"] or len(data["name"]) > 150:
            return self.show_form(
                data,
                "Название должно содержать от 1 до 150 символов.",
                status=_400,
            )

        if len(data["description"]) > 3000:
            return self.show_form(
                data,
                "Описание должно быть не длиннее 3000 символов.",
                status=_400,
            )

        # Проверяем цену как строку: цифры и до двух знаков после точки.
        price_text = data["price"].replace(",", ".")
        parts = price_text.split(".")

        valid_price = (
            len(price_text) <= 12
            and len(parts) <= 2
            and parts[0].isascii()
            and parts[0].isdigit()
        )

        if len(parts) == 2:
            valid_price = (
                valid_price
                and parts[1].isascii()
                and parts[1].isdigit()
                and len(parts[1]) <= 2
            )

        if not valid_price:
            return self.show_form(
                data,
                "Укажи цену, например 1500 или 1500.50.",
                status=_400,
            )

        price = float(price_text)

        if price <= 0 or price > 1000000000:
            return self.show_form(
                data,
                "Цена должна быть больше нуля и не больше миллиарда.",
                status=_400,
            )

        category_id = self.read_id(data["category_id"])

        if (
            category_id is None
            or category_model.get_by_id(category_id) is None
        ):
            return self.show_form(
                data,
                "Выбери существующую категорию.",
                status=_400,
            )

        if not data["image_path"]:
            data["image_path"] = "/static/images/no-image.svg"

        images_dir = Path("static/images").resolve()
        image_path = data["image_path"]

        if not image_path.startswith("/static/images/"):
            return self.show_form(
                data,
                "Путь к картинке должен начинаться с /static/images/.",
                status=_400,
            )

        # Проверяем файл и запрещаем выход за пределы папки картинок.
        file_path = Path(image_path[1:]).resolve()

        if (
            not file_path.is_relative_to(images_dir)
            or not file_path.is_file()
            or file_path.suffix.lower() not in (
                ".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"
            )
        ):
            return self.show_form(
                data,
                "Картинка не найдена в папке static/images.",
                status=_400,
            )

        if product_id is None:
            product_model.create(
                data["name"],
                data["description"],
                price,
                category_id,
                image_path,
            )

        else:
            product_model.update(
                product_id,
                data["name"],
                data["description"],
                price,
                category_id,
                image_path,
            )

        return self.redirect()

    @route("/admin/products/delete", method="POST")
    def delete(self):
        denied = self.check_access()

        if denied is not None:
            return denied

        product_id = self.read_id(
            self.request.post("id", "")
        )

        if (
            product_id is None
            or product_model.get_by_id(product_id) is None
        ):
            return self.html(
                "<h1>Товар не найден</h1>",
                status=_404,
            )

        product_model.delete(product_id)

        return self.redirect()