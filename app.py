import streamlit as st

st.set_page_config(page_title="CampusFoodLink", page_icon="🍔", layout="centered")

# CampusFoodLink browser version of the supplied CustomTkinter prototype.
MAX_ATTEMPTS = 3
MIN_PASSWORD_LENGTH = 8
MAX_CART_ITEMS = 3
NEW_ACCOUNT_BALANCE = 50.00

MENU_ITEMS = [
    {"id": 1, "item": "Cheeseburger", "vendor": "Campus Grill", "place": "Student Center",
     "price": 7.50, "desc": "Made for you between class break"},
    {"id": 2, "item": "Cheese Pizza", "vendor": "Pizza Place", "place": "Dining Hall",
     "price": 4.25, "desc": "Hot, cheesy, and ready for pickup"},
    {"id": 3, "item": "Chicken Bowl", "vendor": "Fresh Bowl", "place": "Library Plaza",
     "price": 8.75, "desc": "Fresh and filling, made to order"},
]

def money(amount):
    return f"-${abs(amount):.2f}" if amount < 0 else f"${amount:.2f}"

def first_name(email):
    return email.split("@")[0].split(".")[0].capitalize()

def is_valid_email(email):
    if " " in email or email.count("@") != 1:
        return False
    name, domain = email.split("@")
    return name != "" and "." in domain and not domain.startswith(".") and not domain.endswith(".")

def initialize_state():
    defaults = {
        "users": {
            "maya.johnson@google.com": "Campus123",
            "jordan.lee@google.com": "Campus123",
            "alex.rivera@google.com": "Campus123",
        },
        "balances": {
            "maya.johnson@google.com": 117.50,
            "jordan.lee@google.com": 45.75,
            "alex.rivera@google.com": 11.25,
        },
        "orders": [],
        "cart": [],
        "current_user": None,
        "failed_attempts": 0,
        "page": "login",
        "notice": "",
        "notice_type": "info",
        "last_order": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

initialize_state()

def set_notice(message, kind="info"):
    st.session_state.notice = message
    st.session_state.notice_type = kind

def show_notice():
    message = st.session_state.notice
    if message:
        kind = st.session_state.notice_type
        if kind == "success":
            st.success(message)
        elif kind == "error":
            st.error(message)
        elif kind == "warning":
            st.warning(message)
        else:
            st.info(message)
        st.session_state.notice = ""

def cart_total():
    return round(sum(item["price"] for item in st.session_state.cart), 2)

def find_item(item_id):
    return next((item for item in MENU_ITEMS if item["id"] == item_id), None)

def add_to_cart(item_id):
    item = find_item(item_id)
    if item is None:
        return False, "Item not found."
    if len(st.session_state.cart) >= MAX_CART_ITEMS:
        return False, f"Cart is full ({MAX_CART_ITEMS} items max)."
    st.session_state.cart.append(item.copy())
    return True, f"Added {item['item']}."

def active_order(email):
    for order in reversed(st.session_state.orders):
        if order["email"] == email and order["status"] != "Complete":
            return order
    return None

def unique_join(values):
    return ", ".join(dict.fromkeys(values))

def order_summary(order):
    vendors = unique_join([item["vendor"] for item in order["items"]])
    places = unique_join([item["place"] for item in order["items"]])
    names = unique_join([item["item"] for item in order["items"]])
    return vendors, places, names

def logout():
    st.session_state.current_user = None
    st.session_state.cart = []
    st.session_state.page = "login"
    st.session_state.failed_attempts = 0
    set_notice("You have been signed out.", "success")

def go(page):
    st.session_state.page = page
    st.session_state.notice = ""

# Styling: blue background, pale cards, and navy accents inspired by the desktop prototype.
st.markdown("""
<style>
.stApp { background: #3e8ace; }
.block-container { max-width: 760px; padding-top: 2rem; padding-bottom: 2rem; }
h1, h2, h3, p, label, .stMarkdown { color: #102b3a; }
.brand-title { text-align:center; font-size:2.2rem; font-weight:800; margin-bottom:0; color:#071d2a; }
.brand-subtitle { text-align:center; font-size:1.15rem; font-weight:650; margin-top:0.2rem; margin-bottom:1.5rem; color:#071d2a; }
.panel { background:#cfdbe6; border:2px solid #1a4a63; border-radius:16px; padding:1rem 1.1rem; margin:0.65rem 0; }
.small-muted { color:#263f4d; font-size:0.92rem; }
div.stButton > button, div.stFormSubmitButton > button {
    border:2px solid #1a4a63; border-radius:10px; font-weight:700;
    background:#cfdbe6; color:#102b3a; min-height:2.6rem;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    border-color:#102b3a; background:#bedbed; color:#102b3a;
}
[data-testid="stForm"] { background:rgba(207,219,230,.65); border:1px solid #1a4a63; border-radius:14px; padding:1rem; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="brand-title">CampusFoodLink</div>', unsafe_allow_html=True)
if st.session_state.current_user is None:
    st.markdown('<div class="brand-subtitle">Your next bite,<br>One tap closer</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="brand-subtitle">Your campus meals, one tap closer</div>', unsafe_allow_html=True)

show_notice()

# ----------------------------- Signed-out pages -----------------------------
if st.session_state.current_user is None:
    login_tab, signup_tab = st.tabs(["Student Sign In", "Student Sign Up"])

    with login_tab:
        if st.session_state.failed_attempts >= MAX_ATTEMPTS:
            st.error("Too many attempts. Refresh the app session to try again.")
        with st.form("login_form"):
            email = st.text_input("Email Address", placeholder="student@example.edu")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted and st.session_state.failed_attempts < MAX_ATTEMPTS:
            email = email.strip().lower()
            if not email or not password:
                set_notice("Enter your email and password.", "error")
                st.rerun()
            elif email in st.session_state.users and st.session_state.users[email] == password:
                st.session_state.current_user = email
                st.session_state.failed_attempts = 0
                st.session_state.page = "home"
                set_notice(f"Welcome back, {first_name(email)}!", "success")
                st.rerun()
            else:
                st.session_state.failed_attempts += 1
                remaining = MAX_ATTEMPTS - st.session_state.failed_attempts
                message = ("Too many attempts. Refresh the app session to try again."
                           if remaining == 0 else f"Invalid email or password. {remaining} attempt(s) left.")
                set_notice(message, "error")
                st.rerun()

        st.caption("Demo accounts: maya.johnson@google.com, jordan.lee@google.com, alex.rivera@google.com")
        st.caption("Demo password for all three accounts: Campus123")

    with signup_tab:
        with st.form("signup_form"):
            new_email = st.text_input("Email Address", key="signup_email")
            new_password = st.text_input("Password", type="password", key="signup_password")
            confirm = st.text_input("Confirm Password", type="password")
            signup_submitted = st.form_submit_button("Sign Up", use_container_width=True)
        if signup_submitted:
            new_email = new_email.strip().lower()
            if not new_email or not new_password or not confirm:
                set_notice("Fill in every field.", "error")
            elif not is_valid_email(new_email):
                set_notice("Enter a valid email address.", "error")
            elif new_email in st.session_state.users:
                set_notice("That email is already registered.", "error")
            elif len(new_password) < MIN_PASSWORD_LENGTH:
                set_notice(f"Password needs {MIN_PASSWORD_LENGTH}+ characters.", "error")
            elif new_password != confirm:
                set_notice("Passwords do not match.", "error")
            else:
                st.session_state.users[new_email] = new_password
                st.session_state.balances[new_email] = NEW_ACCOUNT_BALANCE
                set_notice("Account created. Please log in.", "success")
            st.rerun()

# ------------------------------- Signed-in app ------------------------------
else:
    user = st.session_state.current_user
    st.markdown(f"### Hello {first_name(user)}")
    nav1, nav2, nav3, nav4 = st.columns(4)
    with nav1:
        if st.button("Home", use_container_width=True):
            go("home"); st.rerun()
    with nav2:
        if st.button("Menu", use_container_width=True):
            go("menu"); st.rerun()
    with nav3:
        if st.button("Checkout", use_container_width=True):
            go("checkout"); st.rerun()
    with nav4:
        if st.button("Sign out", use_container_width=True):
            logout(); st.rerun()

    if st.session_state.page == "home":
        st.markdown("#### MEAL-PLAN BALANCE")
        st.markdown(f'<div class="panel"><h2>{money(st.session_state.balances[user])}</h2></div>',
                    unsafe_allow_html=True)
        st.markdown("#### Your active order")
        order = active_order(user)
        if order is None:
            st.info("No active orders yet.")
        else:
            vendors, places, names = order_summary(order)
            st.markdown(
                f'<div class="panel"><b>#{order["id"]} – {order["status"]}</b><br>'
                f'{vendors} – {names}<br>{places} Pickup – {money(order["total"])}</div>',
                unsafe_allow_html=True)
        if st.button("Find something to eat", use_container_width=True):
            go("menu"); st.rerun()

    elif st.session_state.page == "menu":
        st.markdown("#### Find your favorites")
        for item in MENU_ITEMS:
            with st.container(border=True):
                left, right = st.columns([3, 1])
                with left:
                    st.markdown(f"**{item['item']}**")
                    st.write(f"{item['vendor']} – {item['place']}")
                    st.write(f"**{money(item['price'])}**")
                    st.caption(item["desc"])
                with right:
                    if st.button("Add", key=f"add_{item['id']}", use_container_width=True):
                        ok, message = add_to_cart(item["id"])
                        set_notice(message, "success" if ok else "error")
                        st.rerun()
        st.caption(f"Cart: {len(st.session_state.cart)} of {MAX_CART_ITEMS} items")

    elif st.session_state.page == "checkout":
        st.markdown("#### Review & Checkout")
        st.markdown("**Your cart**")
        if not st.session_state.cart:
            st.info("No items yet.")
        else:
            for index, item in enumerate(st.session_state.cart):
                st.write(f"{item['item']} — 1 × {money(item['price'])}")
            if st.button("Clear cart"):
                st.session_state.cart = []
                st.rerun()

        balance = st.session_state.balances[user]
        total = cart_total()
        remaining = round(balance - total, 2)
        with st.container(border=True):
            st.write(f"Meal-plan balance: **{money(balance)}**")
            st.write(f"Order total: **{money(total)}**")
            st.write(f"Remaining balance: **{money(remaining)}**")

        if st.button(f"Place order - {money(total)}", use_container_width=True):
            if not st.session_state.cart:
                set_notice("Your cart is empty.", "error")
            elif total > balance:
                set_notice("Not enough meal-plan balance.", "error")
            else:
                order = {
                    "id": len(st.session_state.orders) + 1,
                    "email": user,
                    "items": [item.copy() for item in st.session_state.cart],
                    "total": total,
                    "status": "Pending",
                }
                st.session_state.balances[user] = round(balance - total, 2)
                st.session_state.orders.append(order)
                st.session_state.cart = []
                st.session_state.last_order = order
                st.session_state.page = "confirmation"
                set_notice("Your order has been placed.", "success")
            st.rerun()

    elif st.session_state.page == "confirmation":
        order = st.session_state.last_order
        if not order or order["email"] != user:
            st.info("No recent order to display.")
        else:
            vendors, places, names = order_summary(order)
            st.markdown("#### You’re on the list")
            with st.container(border=True):
                st.markdown(f"**Order #{order['id']}**")
                st.write(f"{order['status']} – {vendors}")
            with st.container(border=True):
                st.write(f"Pickup – {places}")
                st.write(f"Paid from balance – {money(order['total'])}")
                st.write(f"Remaining balance – {money(st.session_state.balances[user])}")
                st.write(f"Order – {names}")
            if st.button("Browse menu", use_container_width=True):
                go("menu"); st.rerun()

st.markdown("---")
st.caption("CampusFoodLink is a demonstration prototype. Accounts, balances, carts, and orders are temporary session data. No real payments are processed.")
