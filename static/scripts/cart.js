let saving = false;

/**
 * Отключает или включает поля и кнопки форм корзины.
 * 
 * @param {boolean} value - true для отключения, false для включения.
 */
function setBusy(value) {
    const controls = document.querySelectorAll(
        ".cart-action input, .cart-action button"
    );

    for (const control of controls) {
        control.disabled = value;
    }
}

/**
 * Обновляет счётчик, количество товаров и суммы по ответу сервера.
 * Удаляет со страницы строки товаров, которых больше нет в корзине.
 * 
 * @param {Object} data - Состояние корзины, полученное с сервера. 
 */
function showCart(data) {
    document.getElementById("cart-count").textContent = data.count;

    const totalElement = document.getElementById("cart-total");

    if (totalElement) {
        totalElement.textContent = data.total;
    }

    const rows = document.querySelectorAll(".cart-row");

    for (const row of rows) {
        const item = data.items.find(function (item) {
            return String(item.product_id) === row.dataset.productId;
        });

        if (!item) {
            row.remove();
            continue;
        }

        row.dataset.price = item.price;

        row.querySelector('input[name="quantity"]').value = item.quantity;
        row.querySelector(".line-total").textContent = item.line_total;
    }

    const emptyMessage = document.getElementById("cart-empty");

    if (emptyMessage) {
        emptyMessage.textContent = data.items.length === 0
            ? "Корзина пока пустая."
            : "";
    }
}

/**
 * Пересчитывает сумму на странице при изменении количества товаров.
 */
function recalculateCart() {
    const rows = document.querySelectorAll(".cart-row");

    let total = 0;
    let valid = true;

    for (const row of rows) {
        const input = row.querySelector('input[name="quantity"]');
        const lineTotalElement = row.querySelector(".line-total");

        if (!input.checkValidity()) {
            lineTotalElement.textContent = "—";
            valid = false;
            continue;
        }

        const price = Math.round(Number(row.dataset.price) * 100);
        const lineTotal = price * Number(input.value);

        lineTotalElement.textContent = (lineTotal / 100).toFixed(2);
        total += lineTotal;
    }

    const totalElement = document.getElementById("cart-total");

    totalElement.textContent = valid
        ? (total / 100).toFixed(2)
        : "—";
}

/**
 * Отправляет форму корзины на сервер без перезагрузки страницы.
 * @param {HTMLFormElement} form - Форма добавления, изменения или удаления товара. 
 */
async function sendCartForm(form) {
    if (saving || !form.reportValidity()) {
        return;
    }

    // Данные читаем до отключения полей.
    const body = new URLSearchParams(new FormData(form));
    const message = document.getElementById("cart-message");

    saving = true;
    setBusy(true);
    message.textContent = "Сохранение...";

    try {
        const response = await fetch(form.action, {
            method: "POST",
            headers: {
                "Accept": "application/json"
            },
            body: body
        });

        if (response.redirected) {
            window.location.href = response.url;
            return;
        }

        if (!response.ok) {
            throw new Error("Ошибка сохранения");
        }

        const data = await response.json();

        showCart(data);
        message.textContent = "Корзина обновлена.";
    } catch (error) {
        message.textContent =
            "Не удалось подтвердить сохранение. Обнови страницу для проверки корзины.";
    } finally {
        saving = false;
        setBusy(false);
    }
}

const cartForms = document.querySelectorAll(".cart-action");

for (const form of cartForms) {
    form.addEventListener("submit", function (event) {
        event.preventDefault();
        sendCartForm(form);
    });
}

const quantityInputs = document.querySelectorAll(
    '.cart-row input[name="quantity"]'
);

for (const input of quantityInputs) {
    input.addEventListener("input", function () {
        recalculateCart();

        document.getElementById("cart-message").textContent =
            "Количество изменено.";
    });

    input.addEventListener("change", function () {
        input.form.requestSubmit();
    });
}

const checkoutForm = document.getElementById("checkout-form");

if (checkoutForm) {
    checkoutForm.addEventListener("submit", function (event) {
        if (saving) {
            event.preventDefault();

            document.getElementById("cart-message").textContent =
                "Дождись сохранения корзины и нажми ещё раз.";
        }
    });
}