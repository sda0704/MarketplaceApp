"""Контроллер товаров."""
from base_controller import BaseController
from decorators import route
from models import product as product_model
from models import category as category_model
from constants import _404


class ProductController(BaseController):
    """Отвечает за страницы товаров."""

    @route("/products", method="GET")
    def list(self):
        """Показывает все товары или товары выбранной категории."""
        categories = category_model.get_all()
        
        category_id = self.request.get("category")
        
        title = "Каталог товаров"
        
        if category_id is None:
            products = product_model.get_all()
        else:
            #Параметры запроса приходят строками
            if not category_id.isascii() or not category_id.isdigit():
                return self.html(
                    "<h1>Категория не найдена</h1>",
                    status = _404
                )
            
            #Проверяем диапозон до передачи числа в SQLite.
            category_id = int(category_id) if len(category_id) <= 19 else 0
            
            if category_id < 1 or category_id > 9223372036854775807:
                return self.html(
                    "<h1>Категория не найдена</h1>",
                    status=_404
                )

            category = category_model.get_by_id(category_id)

            if category is None:
                return self.html(
                    "<h1>Категория не найдена</h1>",
                    status=_404
                )

            title = category["name"]
            products = product_model.get_by_category(category_id)

        env = {
            "title": title,
            "categories": categories,
            "products": products
        }

        content = self.render("products.html", env)
        page = self.build_page(title, content)

        return self.html(page)

    
    def detail(self, product_id):
        """Показывает страницу одного товара"""
        product = product_model.get_by_id(product_id)
        
        if product is None:
            return self.html(
                "<h1>Товар не найден</h1>",
                status=_404
            )
            
        content = self.render(
             "product_detail.html",
            {
            "name": product["name"],
            "description": product["description"] or "",
            "price": product["price"]
            }
        )
        
        page = self.build_page(product["name"], content)
        
        return self.html(page)