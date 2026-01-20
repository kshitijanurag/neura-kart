import flet as ft
import json
import os
from extract_product_data import extract_product_data
import hashlib
from time import sleep
import locale
from Client import AutonomousAgent
from price_parser import parse_price
from asyncio import new_event_loop

locale.setlocale(locale.LC_ALL, "")

CART_FILE = "cart.json"

import hashlib
import json


def product_id(product: dict) -> str:
    parts = [
        product.get("link"),
        product.get("image"),
        product.get("title"),
        product.get("brand"),
    ]

    base = "|".join(str(part) for part in parts if part)

    if not base:
        base = json.dumps(product, sort_keys=True)

    return hashlib.md5(base.encode()).hexdigest()


class CartManager:
    products = [
        {"link": "https://amzn.in/d/7uotqJO", "price": 79999.0},
        {"link": "https://amzn.in/d/6N0oWOq", "price": 79999.0},
        {"link": "https://dl.flipkart.com/s/1lHPMONNNN", "price": 79999.0},
    ]

    cart = {}

    def load_cart():
        if os.path.exists(CART_FILE):
            with open(CART_FILE, "r") as file:
                CartManager.cart = json.load(file)

    def save_cart():
        with open(CART_FILE, "w") as file:
            json.dump(CartManager.cart, file)

    def add_item(product: dict, quantity: int = 1, link: str = None):
        pid = product_id(product)

        if pid in CartManager.cart:
            CartManager.cart[pid]["quantity"] += quantity
        else:
            CartManager.cart[pid] = {
                "title": product.get("title"),
                "image": product.get("image"),
                "brand": product.get("brand"),
                "price": product.get("price", 0),
                "rating": product.get("rating"),
                "rating_count": product.get("rating_count"),
                "quantity": quantity,
                "link": link,
            }

        CartManager.save_cart()

    def update_product_quantity(product_id: str, quantity: int):
        if quantity <= 0:
            CartManager.cart.pop(product_id, None)
        elif product_id in CartManager.cart:
            CartManager.cart[product_id]["quantity"] = quantity
        CartManager.save_cart()

    def item_count():
        return sum(item["quantity"] for item in CartManager.cart.values())

    def calculate_total_price():
        return sum(
            item["price"] * item["quantity"] for item in CartManager.cart.values()
        )


class Products(ft.View):
    def __init__(self, page):
        super().__init__(route="/")
        self.page = page
        self.bgcolor = ft.colors.BLUE_900
        self.grid = ft.Row(wrap=True, spacing=20, run_spacing=20)
        self.build()

    def build(self):
        self.loader = ft.ProgressRing(visible=False)
        self.badge_text = ft.Text("0", size=15, color="white")

        self.badge = ft.Container(
            width=25,
            height=25,
            bgcolor=ft.colors.RED,
            border_radius=12.5,
            alignment=ft.alignment.center,
            content=self.badge_text,
            visible=False,
            right=4,
            top=4,
        )

        self.search_field = ft.TextField(
            hint_text="Search products...",
            border=ft.InputBorder.NONE,
            bgcolor=ft.colors.TRANSPARENT,
            text_size=20,
            expand=True,
        )

        provider = "GoogleGenAI"
        model = "gemini-2.5-flash"
        task_type = "shopping"

        llm_dropdown = ft.Dropdown(
            label="Select LLM Provider",
            width=280,
            value="gemini",
            border_radius=30,
            border_color=ft.colors.BLUE_400,
            focused_border_color=ft.colors.BLUE_300,
            text_style=ft.TextStyle(color=ft.colors.WHITE, size=16),
            bgcolor=ft.colors.with_opacity(0.18, ft.colors.WHITE),
            options=[
                ft.dropdown.Option("gemini", "✨  Gemini"),
                ft.dropdown.Option("openai", "🤖  OpenAI"),
                ft.dropdown.Option("deepseek", "🔍  DeepSeek"),
                ft.dropdown.Option("grok", "🚀  Grok"),
            ],
        )

        def on_search_click(e):
            query = self.search_field.value.strip()

            if not query:
                return

            new_event_loop().run_until_complete(run_search(query))

        async def run_search(query):
            self.loader.visible = True
            self.page.update()

            sleep(5)
            if task_type == "shopping":
                apps = ["Amazon"]
                item_type = "product"
            elif task_type == "food":
                apps = ["Zomato", "Swiggy"]
                item_type = "food item"
            else:
                apps = ["Blinkit", "bigbasket"]
                item_type = "grocery item"

            agent = AutonomousAgent()
            products = await agent.search(apps, query)

            CartManager.products = products
            self.create_products()
            self.page.update()
            sleep(5)
            self.loader.visible = False
            self.page.update()

        self.controls = [
            ft.Container(
                padding=20,
                content=ft.Row(
                    [
                        ft.Container(expand=True),
                        ft.Column(
                            [
                                ft.Text("Shop", size=40, weight=ft.FontWeight.BOLD),
                                ft.Text(
                                    "Select items from the menu below and add to cart",
                                    size=20,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Container(
                            expand=True,
                            content=ft.Row(
                                [
                                    ft.Stack(
                                        [
                                            ft.IconButton(
                                                icon=ft.icons.SHOPPING_CART,
                                                icon_size=40,
                                                on_click=lambda _: self.page.go(
                                                    "/cart"
                                                ),
                                            ),
                                            self.badge,
                                        ]
                                    )
                                ],
                                alignment=ft.MainAxisAlignment.END,
                            ),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ),
            ft.Container(
                alignment=ft.alignment.center,
                margin=ft.margin.only(bottom=20),
                content=ft.Row(
                    spacing=20,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        llm_dropdown,
                        ft.Container(
                            width=600,
                            blur=20,
                            height=64,
                            bgcolor=ft.colors.with_opacity(0.18, ft.colors.WHITE),
                            border_radius=40,
                            padding=ft.padding.symmetric(horizontal=24, vertical=12),
                            content=ft.Row(
                                spacing=14,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.IconButton(
                                        icon=ft.icons.SEARCH,
                                        icon_size=26,
                                        on_click=lambda e: on_search_click(e),
                                    ),
                                    self.search_field,
                                ],
                            ),
                        ),
                    ],
                ),
            ),
            ft.Container(
                expand=True,
                padding=20,
                content=self.grid,
                alignment=ft.alignment.center,
            ),
        ]

        self.refresh_badge()

    def refresh_badge(self):
        item_count = CartManager.item_count()
        self.badge.visible = item_count > 0
        self.badge_text.value = str(item_count)

    def create_products(self):
        if self.grid.controls:
            self.grid.controls.clear()

        for product in CartManager.products:
            quantity = ft.Text("1", size=16)

            product_data = extract_product_data(product["link"])

            if product_data.get("price"):
                raw_price = float(product_data["price"])
            elif product.price:
                raw_price = float(product.price)
            else:
                raw_price = 0.0
            product_data["price"] = raw_price

            price = ft.Text(f"₹{raw_price}")

            def update_buttons():
                minus_button.disabled = int(quantity.value) <= 1
                self.page.update()

            def handle_increase(
                e, product_quantity=quantity, price=raw_price, total_price=price
            ):
                product_quantity.value = str(int(product_quantity.value) + 1)
                total_price.value = f"₹{int(product_quantity.value) * price}"
                update_buttons()
                self.page.update()

            def handle_decrease(
                e, product_quantity=quantity, price=raw_price, total_price=price
            ):
                if int(product_quantity.value) > 1:
                    product_quantity.value = str(int(product_quantity.value) - 1)
                    total_price.value = f"₹{int(product_quantity.value) * price:n}"
                    update_buttons()
                    self.page.update()

            def add(e, product_quantity=quantity):
                CartManager.add_item(
                    product_data, int(product_quantity.value), product["link"]
                )
                self.refresh_badge()

                new_event_loop().run_until_complete(add_to_cart(product["link"]))

                self.page.snack_bar = ft.SnackBar(
                    content=ft.Row(
                        [
                            ft.Icon(ft.icons.CHECK_CIRCLE, color=ft.colors.WHITE),
                            ft.Text("Added to cart", color=ft.colors.WHITE),
                        ],
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor=ft.colors.GREEN,
                    open=True,
                    duration=3000,
                )
                self.page.snack_bar.open = True
                self.page.update()

            async def add_to_cart(link):
                self.loader.visible = True
                self.page.update()
                agent = AutonomousAgent()
                await agent.add_to_cart(link)

            def rating_stars(rating: float, max_stars: int = 5):
                stars = []

                for i in range(max_stars):
                    if rating >= i + 1:
                        icon = ft.icons.STAR
                    elif rating >= i + 0.5:
                        icon = ft.icons.STAR_HALF
                    else:
                        icon = ft.icons.STAR_BORDER

                    stars.append(
                        ft.Icon(
                            icon,
                            color=ft.colors.AMBER,
                            size=16,
                        )
                    )

                return ft.Row(
                    stars,
                    spacing=2,
                    alignment="center",
                )

            card = ft.Container(
                width=260,
                border_radius=14,
                padding=16,
                animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_OUT),
                blur=ft.Blur(10, 10),
                bgcolor=ft.colors.with_opacity(0.075, ft.colors.WHITE),
                border=ft.border.all(1, ft.colors.with_opacity(0.075, ft.colors.WHITE)),
                shadow=ft.BoxShadow(
                    blur_radius=30,
                    color=ft.colors.with_opacity(0.075, ft.colors.WHITE),
                ),
                content=ft.Column(
                    [
                        ft.Container(
                            height=120,
                            border_radius=8,
                            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                            content=ft.Image(
                                src=product_data["image"],
                                fit=ft.ImageFit.COVER,
                            ),
                        ),
                        ft.Text(
                            product_data["title"],
                            size=16,
                            weight="bold",
                            max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            text_align="center",
                        ),
                        rating_stars(
                            float(product_data["rating"])
                            if product_data["rating"]
                            else 0
                        ),
                        ft.Text(
                            f"₹{raw_price}",
                            size=16,
                            weight="bold",
                        ),
                        ft.Row(
                            [
                                minus_button := ft.IconButton(
                                    icon=ft.icons.REMOVE,
                                    on_click=handle_decrease,
                                ),
                                quantity,
                                ft.IconButton(
                                    icon=ft.icons.ADD,
                                    on_click=handle_increase,
                                ),
                            ],
                            alignment="center",
                        ),
                        ft.ElevatedButton(
                            "Add to Cart",
                            width=float("inf"),
                            on_click=lambda e: add(e),
                        ),
                    ],
                    spacing=8,
                    horizontal_alignment="center",
                ),
            )

            self.grid.controls.append(card)


class Cart(ft.View):
    def __init__(self, page):
        super().__init__(
            route="/cart",
            horizontal_alignment="center",
            vertical_alignment="start",
        )
        self.page = page
        self.bgcolor = ft.colors.BLUE_900
        self.items = ft.Column(spacing=10)
        self.total_text = ft.Text(size=25, weight=ft.FontWeight.BOLD)
        self.build()

    def build(self):
        if not CartManager.cart:
            button = ft.ElevatedButton(
                width=205,
                height=75,
                bgcolor=ft.colors.GREEN_700,
                on_click=lambda _: self.page.go("/checkout"),
                disabled=True,
                content=ft.Row(
                    [
                        ft.Text(value="Checkout", size=25, color=ft.colors.WHITE),
                        ft.Icon(
                            name=ft.icons.ARROW_FORWARD_IOS_ROUNDED,
                            color=ft.colors.WHITE,
                        ),
                    ]
                ),
            )
        else:
            button = ft.ElevatedButton(
                width=205,
                height=75,
                on_click=lambda _: self.page.go("/checkout"),
                bgcolor=ft.colors.GREEN_700,
                content=ft.Row(
                    [
                        ft.Text(value="Checkout", size=25),
                        ft.Icon(name=ft.icons.ARROW_FORWARD_IOS_ROUNDED),
                    ]
                ),
            )

        self.controls = [
            ft.Column(
                [
                    ft.Container(
                        padding=20,
                        content=ft.IconButton(
                            "arrow_back",
                            icon_size=35,
                            on_click=lambda _: self.page.go("/"),
                        ),
                        alignment=ft.alignment.top_left,
                    ),
                    ft.Container(padding=20, content=self.items),
                    ft.Container(padding=20, content=self.total_text),
                    ft.Divider(thickness=3, color=ft.colors.WHITE38),
                    ft.Container(
                        padding=20,
                        content=button,
                    ),
                ],
                alignment=ft.alignment.center,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            )
        ]

        self.refresh()

    def refresh(self):
        self.items.controls.clear()

        for pid, item in CartManager.cart.items():
            qty = ft.Text(str(item["quantity"]))

            def handle_increase(e, p=pid, q=qty):
                CartManager.update_product_quantity(p, int(q.value) + 1)
                self.refresh()

            def handle_decrease(e, p=pid, q=qty):
                CartManager.update_product_quantity(p, int(q.value) - 1)
                self.refresh()

            row = ft.Container(
                width=750,
                padding=12,
                border_radius=10,
                border=ft.border.all(3, ft.colors.WHITE38),
                content=ft.Row(
                    [
                        ft.Text(item["title"], expand=True, size=20),
                        ft.IconButton(
                            icon=ft.icons.REMOVE, on_click=handle_decrease, icon_size=25
                        ),
                        ft.Text(qty.value, size=20),
                        ft.IconButton(
                            icon=ft.icons.ADD, on_click=handle_increase, icon_size=25
                        ),
                        ft.Text(f"₹{item['price']*item['quantity']}", size=20),
                        ft.IconButton(
                            icon=ft.icons.DELETE,
                            on_click=lambda _, p=pid: (
                                CartManager.update_product_quantity(p, 0),
                                self.refresh(),
                            ),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
            )
            self.items.controls.append(row)

        self.total_text.value = f"Total: ₹{CartManager.calculate_total_price()}"
        self.page.update()


class Checkout(ft.View):
    def __init__(self, page):
        super().__init__(
            route="/checkout",
            horizontal_alignment="center",
            vertical_alignment="center",
        )
        self.page = page
        self.bgcolor = ft.colors.BLUE_900
        self.build()

    def build(self):
        if not CartManager.cart:
            self.controls = [
                ft.Container(
                    alignment=ft.alignment.center,
                    padding=25,
                    width=400,
                    height=320,
                    border_radius=25,
                    bgcolor=ft.colors.with_opacity(ft.colors.WHITE, 0.1),
                    blur=ft.Blur(10, 10),
                    border=ft.border.all(
                        1, ft.colors.with_opacity(ft.colors.WHITE, 0.3)
                    ),
                    shadow=ft.BoxShadow(
                        color=ft.colors.with_opacity(ft.colors.PURPLE_700, 0.4),
                        blur_radius=30,
                        offset=ft.Offset(0, 10),
                    ),
                    gradient=ft.LinearGradient(
                        begin=ft.alignment.top_left,
                        end=ft.alignment.bottom_right,
                        colors=["#9c27b0", "#673ab7"],
                    ),
                    content=ft.Column(
                        [
                            ft.Icon("error_outline", size=50, color="white"),
                            ft.Text(
                                "Your cart is empty",
                                size=24,
                                weight="bold",
                                color="white",
                            ),
                            ft.Text("Add items before checkout", color="white70"),
                            ft.ElevatedButton(
                                "Back to Shop",
                                style=ft.ButtonStyle(
                                    bgcolor=ft.LinearGradient(
                                        begin=ft.alignment.top_left,
                                        end=ft.alignment.bottom_right,
                                        colors=["#9c27b0", "#673ab7"],
                                    ),
                                    color=ft.colors.WHITE,
                                ),
                                on_click=lambda _: self.page.go("/"),
                            ),
                        ],
                        horizontal_alignment="center",
                        spacing=15,
                    ),
                ),
            ]
            return

        self.controls = [
            ft.Column(
                [
                    ft.Container(
                        padding=20,
                        content=ft.IconButton(
                            "arrow_back",
                            icon_size=35,
                            on_click=lambda _: self.page.go("/cart"),
                        ),
                        alignment=ft.alignment.top_left,
                    ),
                    ft.Container(
                        padding=20,
                        alignment=ft.alignment.center,
                        content=ft.Container(
                            width=360,
                            gradient=ft.LinearGradient(
                                begin=ft.alignment.top_left,
                                end=ft.alignment.bottom_right,
                                colors=[ft.colors.PURPLE_500, ft.colors.PURPLE_800],
                            ),
                            padding=32,
                            border_radius=20,
                            blur=ft.Blur(14, 14),
                            border=ft.border.all(
                                1, ft.colors.with_opacity(0.1, ft.colors.WHITE)
                            ),
                            shadow=ft.BoxShadow(
                                blur_radius=30,
                                color=ft.colors.with_opacity(0.1, ft.colors.WHITE),
                            ),
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Checkout",
                                        size=36,
                                        weight="bold",
                                    ),
                                    ft.Divider(height=20, color="transparent"),
                                    ft.Text(
                                        f"Total: ₹{CartManager.calculate_total_price()}",
                                        size=26,
                                        weight="bold",
                                    ),
                                    ft.Divider(height=30, color="transparent"),
                                    ft.ElevatedButton(
                                        "Place Order",
                                        icon=ft.icons.CHECK_CIRCLE,
                                        bgcolor=ft.colors.GREEN,
                                        height=50,
                                        style=ft.ButtonStyle(
                                            shape=ft.RoundedRectangleBorder(radius=18),
                                        ),
                                        on_click=self.place_order,
                                    ),
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                        ),
                    ),
                ]
            )
        ]

    def place_order(self, e):
        if not CartManager.cart:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Row(
                    [
                        ft.Icon(ft.icons.CANCEL, color=ft.colors.WHITE),
                        ft.Text("Cart is empty", color=ft.colors.WHITE),
                    ],
                    spacing=10,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                bgcolor=ft.colors.RED,
                open=True,
                duration=3000,
            )
            self.page.snack_bar.open = True
            self.page.update()
            return

        self.page.update()
        sleep(5)

        self.controls = [
            ft.Container(
                alignment=ft.alignment.center,
                content=ft.Container(
                    width=360,
                    gradient=ft.LinearGradient(
                        begin=ft.alignment.top_left,
                        end=ft.alignment.bottom_right,
                        colors=[ft.colors.PURPLE_500, ft.colors.PURPLE_800],
                    ),
                    padding=32,
                    border_radius=20,
                    blur=ft.Blur(14, 14),
                    border=ft.border.all(
                        1, ft.colors.with_opacity(0.1, ft.colors.WHITE)
                    ),
                    shadow=ft.BoxShadow(
                        blur_radius=30,
                        color=ft.colors.with_opacity(0.1, ft.colors.WHITE),
                    ),
                    content=ft.Column(
                        [
                            ft.ProgressRing(width=50, height=50),
                            ft.Divider(height=20, thickness=1, color=ft.colors.WHITE38),
                            ft.Text(
                                "Checkout",
                                size=36,
                                weight="bold",
                            ),
                            ft.Divider(height=20, color="transparent"),
                            ft.Text(
                                f"Total: ₹{CartManager.calculate_total_price()}",
                                size=26,
                                weight="bold",
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            )
        ]

        self.page.update()

        def extract_order_items(products_values):
            products_list = list(products_values)

            order_items = []

            for p in products_list:
                order_items.append(
                    {
                        "title": p.get("title"),
                        "link": p["link"],
                        "amount": float(p["price"]),
                        "quantity": int(p.get("quantity", 1)),
                    }
                )

            return order_items

        async def checkout(order_items):
            self.page.update()
            agent = AutonomousAgent()
            await agent.checkout(order_items)

        items = extract_order_items(CartManager.cart.values())
        new_event_loop().run_until_complete(checkout(items))

        self.controls = [
            ft.Container(
                alignment=ft.alignment.center,
                content=ft.Container(
                    width=360,
                    gradient=ft.LinearGradient(
                        begin=ft.alignment.top_left,
                        end=ft.alignment.bottom_right,
                        colors=[ft.colors.PURPLE_500, ft.colors.PURPLE_800],
                    ),
                    padding=32,
                    border_radius=20,
                    blur=ft.Blur(14, 14),
                    border=ft.border.all(
                        1, ft.colors.with_opacity(0.1, ft.colors.WHITE)
                    ),
                    shadow=ft.BoxShadow(
                        blur_radius=30,
                        color=ft.colors.with_opacity(0.1, ft.colors.WHITE),
                    ),
                    content=ft.Column(
                        [
                            ft.Icon(
                                ft.icons.CHECK_CIRCLE, color=ft.colors.GREEN, size=50
                            ),
                            ft.Divider(height=20, thickness=1, color=ft.colors.WHITE38),
                            ft.Text(
                                "Checkout successful!",
                                size=36,
                                weight="bold",
                            ),
                            ft.Divider(height=20, color="transparent"),
                            ft.Text(
                                f"Total: ₹{CartManager.calculate_total_price()}",
                                size=26,
                                weight="bold",
                            ),
                            ft.Divider(height=30, color="transparent"),
                            ft.ElevatedButton(
                                "Go to Shop",
                                height=50,
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=12),
                                ),
                                # on_click=self.page.go("/"),
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        alignment=ft.alignment.center,
                    ),
                ),
            )
        ]

        CartManager.cart.clear()

        self.page.update()


def main(page: ft.Page):
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.bgcolor = ft.colors.BLUE_800

    CartManager.load_cart()

    def route_change(_):
        page.views.clear()

        if page.route == "/":
            page.views.append(Products(page))
        elif page.route == "/cart":
            page.views.append(Cart(page))
        elif page.route == "/checkout":
            page.views.append(Checkout(page))

        page.update()

    page.on_route_change = route_change
    page.go("/")


ft.app(target=main)
