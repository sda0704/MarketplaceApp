"""Роутер"""
from request import Request
from response import Response
import static_files
from constants import _404

class Router:
    """Хранит маршруты и вызывает нужный метод контроллера."""

    def __init__(self):
        """Создаёт пустую таблицу маршрутов."""
        self.routes = []

    def register(self, controller_class):
        """Регистрирует все методы контроллера, помеченные @route.

        controller_class - класс контроллера."""

        for attr_name in dir(controller_class):
            method = getattr(controller_class, attr_name)

            if not hasattr(method, "_route_path"):
                continue

            path = method._route_path
            http_method = method._route_method

            self.routes.append((path, http_method, controller_class, attr_name))
            print(f"[route] {http_method:6} {path} -> {controller_class.__name__}.{attr_name}")

    def register_all(self):
        from controllers.home_controller import HomeController
        from controllers.product_controller import ProductController
        from controllers.user_controller import UserController
        from controllers.cart_controller import CartController
        from controllers.order_controller import OrderController
        from controllers.admin_controller import AdminController

        self.register(HomeController)
        self.register(ProductController)
        self.register(UserController)
        self.register(CartController)
        self.register(OrderController)
        self.register(AdminController)

    def handle(self, environ, start_response):
        """Обрабатывает запрос: находит маршрут и вызывает контроллер.

        environ - словарь.
        start_response - функция, которой отдаём статус и заголовки.
        Возвращает список байтов.
        """
        request = Request(environ)

        if request.method == "GET" and request.path.startswith("/static/"):
            response = static_files.get_response(request.path)

            return response.to_wsgi(start_response)

        # Разбиваем путь на части.
        # Превращает /product/5 в ["", "product": "5"]
        parts = request.path.split("/")
        
        if (
            request.method == "GET"
            and len(parts) == 3
            and parts[1] == "product"
            and parts[2].isascii()
            and parts[2].isdigit()
        ):
            from controllers.product_controller import ProductController
            
            product_id = int(parts[2])
            
            controller = ProductController(request)
            response = controller.detail(product_id)
            
            return response.to_wsgi(start_response)

        # Пробегаем по таблице маршрутов и ищем подходящий.
        for path, http_method, controller_class, action_name in self.routes:
            if path == request.path and http_method == request.method:
                controller = controller_class(request)

                action = getattr(controller, action_name)
                response = action()

                if not isinstance(response, Response):
                    response = Response(body=str(response))

                return response.to_wsgi(start_response)

        response = Response(body="<h1>404 — Страница не найдена</h1>",
                            status=_404)
        return response.to_wsgi(start_response)