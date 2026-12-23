from http.cookies import CookieError, SimpleCookie
from secrets import token_urlsafe


COOKIE_NAME = "market_session"
sessions = {}


def get_token(request):
    """Читает токен сессии из cookie запроса."""
    cookies = SimpleCookie()

    try:
        cookies.load(request.environ.get("HTTP_COOKIE", ""))
    except CookieError:
        return None

    cookie = cookies.get(COOKIE_NAME)

    if cookie is None:
        return None

    return cookie.value


def create_session(username):
    """Создаёт сессию и возвращает её токен."""
    token = token_urlsafe(32)
    sessions[token] = username
    return token


def get_username(request):
    """Возвращает логин пользователя или None."""
    token = get_token(request)
    return sessions.get(token)


def end_session(request):
    """Удаляет текущую сессию, если она существует."""
    token = get_token(request)
    sessions.pop(token, None)