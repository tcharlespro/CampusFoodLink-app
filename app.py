import os
from flask import Flask, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "campusfoodlink-demo-change-this-key")

# Demonstration data only. Data resets when the server restarts.
users = {
    "maya.johnson@google.com": "Campus123",
    "jordan.lee@google.com": "Campus123",
    "alex.rivera@google.com": "Campus123",
}
balances = {
    "maya.johnson@google.com": 117.50,
    "jordan.lee@google.com": 45.75,
    "alex.rivera@google.com": 11.25,
}
menu_items = [
    {"id": 1, "item": "Cheeseburger", "vendor": "Campus Grill", "place": "Student Center", "price": 7.50, "desc": "Made for you between class break"},
    {"id": 2, "item": "Cheese Pizza", "vendor": "Pizza Place", "place": "Dining Hall", "price": 4.25, "desc": "Hot, cheesy, and ready for pickup"},
    {"id": 3, "item": "Chicken Bowl", "vendor": "Fresh Bowl", "place": "Library Plaza", "price": 8.75, "desc": "Fresh and filling, made to order"},
]
orders = []


def current_email():
    return session.get("email")


def cart_items():
    return session.get("cart", [])


def cart_total(items=None):
    items = cart_items() if items is None else items
    return round(sum(item["price"] for item in items), 2)


def get_active_order(email):
    for order in reversed(orders):
        if order["email"] == email and order["status"] != "Complete":
            return order
    return None


def first_name(email):
    return email.split("@")[0].split(".")[0].capitalize()


def money(value):
    return f"${value:,.2f}"


@app.context_processor
def inject_globals():
    email = current_email()
    items = cart_items()
    return {
        "signed_in": bool(email),
        "current_name": first_name(email) if email else "",
        "cart_count": len(items),
        "money": money,
    }


@app.route("/")
def index():
    if current_email():
        return redirect(url_for("home"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_email():
        return redirect(url_for("home"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Enter your email and password.", "error")
        elif email in users and users[email] == password:
            session.clear()
            session["email"] = email
            session["cart"] = []
            return redirect(url_for("home"))
        else:
            flash("Invalid email or password.", "error")
    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if current_email():
        return redirect(url_for("home"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        if not email or not password or not confirm:
            flash("Fill in every field.", "error")
        elif " " in email or email.count("@") != 1 or "." not in email.split("@")[-1]:
            flash("Enter a valid email address.", "error")
        elif email in users:
            flash("That email is already registered.", "error")
        elif len(password) < 8:
            flash("Password needs at least 8 characters.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        else:
            users[email] = password
            balances[email] = 50.00
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("signup.html")


@app.route("/home")
def home():
    email = current_email()
    if not email:
        return redirect(url_for("login"))
    return render_template("home.html", balance=balances[email], order=get_active_order(email))


@app.route("/menu")
def menu():
    if not current_email():
        return redirect(url_for("login"))
    return render_template("menu.html", menu_items=menu_items)


@app.post("/cart/add/<int:item_id>")
def add_to_cart(item_id):
    if not current_email():
        return redirect(url_for("login"))
    item = next((product for product in menu_items if product["id"] == item_id), None)
    items = cart_items()
    if item is None:
        flash("Item not found.", "error")
    elif len(items) >= 3:
        flash("Cart is full (3 items maximum).", "error")
    else:
        items.append(item)
        session["cart"] = items
        flash(f"Added {item['item']} to your cart.", "success")
    return redirect(request.referrer or url_for("menu"))


@app.route("/checkout")
def checkout():
    email = current_email()
    if not email:
        return redirect(url_for("login"))
    items = cart_items()
    total = cart_total(items)
    balance = balances[email]
    return render_template("checkout.html", items=items, total=total, balance=balance, remaining=round(balance-total, 2))


@app.post("/cart/clear")
def clear_cart():
    if not current_email():
        return redirect(url_for("login"))
    session["cart"] = []
    flash("Your cart has been cleared.", "success")
    return redirect(url_for("checkout"))


@app.post("/order/place")
def place_order():
    email = current_email()
    if not email:
        return redirect(url_for("login"))
    items = cart_items()
    total = cart_total(items)
    if not items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("checkout"))
    if total > balances[email]:
        flash("Not enough meal-plan balance.", "error")
        return redirect(url_for("checkout"))
    order = {
        "id": max((existing["id"] for existing in orders), default=300) + 1,
        "email": email,
        "items": list(items),
        "total": total,
        "status": "Pending",
    }
    balances[email] = round(balances[email] - total, 2)
    orders.append(order)
    session["cart"] = []
    return redirect(url_for("confirmation", order_id=order["id"]))


@app.route("/order/<int:order_id>")
def confirmation(order_id):
    email = current_email()
    if not email:
        return redirect(url_for("login"))
    order = next((entry for entry in orders if entry["id"] == order_id and entry["email"] == email), None)
    if order is None:
        flash("Order not found.", "error")
        return redirect(url_for("home"))
    vendors = ", ".join(dict.fromkeys(item["vendor"] for item in order["items"]))
    places = ", ".join(dict.fromkeys(item["place"] for item in order["items"]))
    names = ", ".join(dict.fromkeys(item["item"] for item in order["items"]))
    return render_template("confirmation.html", order=order, vendors=vendors, places=places, names=names, balance=balances[email])


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
