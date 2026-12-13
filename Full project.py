import customtkinter as ctk
from tkinter import messagebox

# 1. Mock "backend" data and logic (no real accounts)

MAX_ATTEMPTS = 3          # how many wrong passwords are allowed before login is locked
MIN_PASSWORD_LENGTH = 8   # shortest password allowed at sign up

# A dictionary stores key value pairs. Using the email as the key lets us check
# "Does this account exist?" and "Is the password right?" in one quick lookup.

users = {
    "maya.johnson@google.com": "Campus123",
    "jordan.lee@google.com": "Campus123",
    "alex.rivera@google.com": "Campus123",
}

# These two variables are shared by every screen, so they live at the top of the file.
# Functions that change them must say "global" first (see handle_login and logout).
current_user = None  # email of the signed-in student, or None when nobody is signed in
failed_attempts = 0  # wrong passwords in a row; resets to 0 after a successful login


def is_valid_email(email):
# Very simple check: name@domain.ext with no spaces.
# This keeps the logic readable for a beginner project. It only
# needs to catch obvious typing mistakes, because a real system would confirm the address
# by sending a verification email.
    
# Reject spaces, and require exactly one "@" so we can split into a name and a domain.
    if " " in email or email.count("@") != 1:
        return False
    name, domain = email.split("@")
# The name must not be empty, and the domain needs a dot that is not at the very start or end.

    return name != "" and "." in domain and not domain.startswith(".") and not domain.endswith(".")


def validate_login(email, password):
# Check a login attempt. Returns (True, "") on success or (False, message) on failure.
# Returning a pair (ok, message) lets this function stay "pure": it decides what is wrong,
# and the screen code decides how to show it.

 # Check for empty boxes first so we can give a more helpful message than "invalid".

    if email == "" or password == "":
        return False, "Enter your email and password."
# Both must match: the email has to exist, and its stored password has to equal what was typed.

    if email in users and users[email] == password:
        return True, ""
# One generic message for both "no such account" and "wrong password". If we said which one
# was wrong, someone guessing could use that to find out which emails are registered.

    return False, "Invalid email or password."


def validate_signup(email, password, confirm):
# Check a sign-up attempt. Returns (True, "") if allowed or (False, message) if not.
# The checks run in a fixed order and stop at the first problem, so the user fixes one thing
# at a time and always sees the most basic mistake first.

    if email == "" or password == "" or confirm == "":
        return False, "Fill in every field."
    if not is_valid_email(email):
        return False, "Enter a valid email address."
    if email in users:
# Checked before the password rules so the user does not waste time on a password
# for an email that cannot be used anyway.

        return False, "That email is already registered."
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password needs {MIN_PASSWORD_LENGTH}+ characters."
# The confirmation check comes last: it only matters once the password itself is acceptable.

    if password != confirm:
        return False, "Passwords do not match."
    return True, ""


# 1b. Mock shopping data and logic (no real payments)

MAX_CART_ITEMS = 3           # most items in one order, so the checkout screen always fits
NEW_ACCOUNT_BALANCE = 50.00  # mock starting balance given to every new sign-up

# The menu is a list of dictionaries, one per food item (the same items as the prototype).
# Each item has an id so a button can say exactly which item it means.
menu_items = [
    {"id": 1, "item": "Cheeseburger", "vendor": "Campus Grill", "place": "Student Center",
     "price": 7.50, "desc": "Made for you between class break"},
    {"id": 2, "item": "Cheese Pizza", "vendor": "Pizza Place", "place": "Dining Hall",
     "price": 4.25, "desc": "Hot, cheesy, and ready for pickup"},
    {"id": 3, "item": "Chicken Bowl", "vendor": "Fresh Bowl", "place": "Library Plaza",
     "price": 8.75, "desc": "Fresh and filling, made to order"},
]

# Meal-plan balances in dollars, looked up by email just like the users dictionary.
balances = {
    "maya.johnson@google.com": 117.50,
    "jordan.lee@google.com": 45.75,
    "alex.rivera@google.com": 11.25,
}

# Start with no orders
orders = []

# The cart is a list of menu items the student has chosen but not paid for yet.
# A list can be changed in place (append, clear), so functions can use it without "global".
cart = []


def money(amount):
    # Format dollars the way the prototype shows them: $7.50, or -$1.75 if the number is negative.
    if amount < 0:
        return f"-${abs(amount):.2f}"
    return f"${amount:.2f}"


def first_name(email):
    # "maya.johnson@google.com" becomes "Maya": take the part before the @,
    # then the part before the first dot, then capitalize it.
    return email.split("@")[0].split(".")[0].capitalize()


def find_item(item_id):
    # Look through the menu and return the item with this id, or None if nothing matches.
    for item in menu_items:
        if item["id"] == item_id:
            return item
    return None


def cart_total():
    # Add up the prices in the cart. round(..., 2) removes tiny decimal errors like 7.4999999.
    total = 0
    for item in cart:
        total = total + item["price"]
    return round(total, 2)


def add_to_cart(item_id):
    # Returns (True, message) or (False, message), the same pattern as the login checks.
    item = find_item(item_id)
    if item is None:
        return False, "Item not found."
    if len(cart) >= MAX_CART_ITEMS:
        return False, f"Cart is full ({MAX_CART_ITEMS} items max)."
    cart.append(item)
    return True, f"Added {item['item']}."

def validate_checkout(email):
    if email not in balances:
        return False, "Account not found."
    if len(cart) == 0:
        return False, "Your cart is empty."
    if cart_total() > balances[email]:
        return False, "Not enough meal-plan balance."
    return True, 


def next_order_id():
    # Find the highest order number so far and add 1 (so the order after #303 is #304).
    highest = 0
    for order in orders:
        if order["id"] > highest:
            highest = order["id"]
    return highest + 1


def place_order(email):
    # Only call this after validate_checkout() says OK. It does four things in order:
    # 1) take the total off the balance, 2) save one Pending order, 3) empty the cart, 4) return the order.
    total = cart_total()
    balances[email] = round(balances[email] - total, 2)
    order = {"id": next_order_id(), "email": email, "items": cart.copy(), "total": total, "status": "Pending"}
    # cart.copy() matters: the order keeps its OWN list, so emptying the cart next does not empty the order.
    orders.append(order)
    cart.clear()
    return order


def active_order(email):
    # Return the student's newest order that is not Complete yet, or None if there is none.
    # reversed() walks the list from the newest order to the oldest.
    for order in reversed(orders):
        if order["email"] == email and order["status"] != "Complete":
            return order
    return None


def join_unique(values):
    # Join text values with commas but skip repeats, so two items from one vendor list that vendor once.
    result = []
    for value in values:
        if value not in result:
            result.append(value)
    return ", ".join(result)


def order_summary(order):
    # Turn an order into the three pieces of text the screens show: vendors, pickup places, and items.
    vendors = join_unique([item["vendor"] for item in order["items"]])
    places = join_unique([item["place"] for item in order["items"]])
    names = join_unique([item["item"] for item in order["items"]])
    return vendors, places, names


#2. Window and screens (front end) 

root = ctk.CTk(fg_color='#3e8ace')
root.title('Tkinter Hub')
root.geometry('300x500')

main_title = ctk.CTkLabel(master=root,
    text="CampusFoodLink",
    font=("Agency FB", 20, "bold"),
    text_color="black"
)
main_title.pack(pady=(10, 10))

subtitle_label = ctk.CTkLabel(master=root,
    text="Your next bite,\nOne tap closer",
    font=("Aptos", 20, "bold"),
    text_color="black"
)
subtitle_label.place(x=10, y=70)

# One frame holds whichever screen is showing (login, sign up, or dashboard).

page_frame = ctk.CTkFrame(master=root, width=280, height=300, border_color='black',
                          border_width=1, corner_radius=10, fg_color='#3e8ace')
page_frame.place(x=10, y=135)


def clear_frame():
# Remove everything inside the frame so the next screen can be drawn in the same space.
# Each screen function calls this first. That is how one frame can act like several pages.

    for widget in page_frame.winfo_children():
        widget.destroy()


def make_message_label(y):
# Create an empty label for form messages at height y.
# It starts with a transparent background and no text, so nothing shows until show_message()
# fills it in. Creating it up front means the layout does not jump when a message appears.
    
    label = ctk.CTkLabel(master=page_frame, text="", width=270, height=26, corner_radius=6,
                         font=("Aptos", 12, "bold"), fg_color="transparent", text_color="white")
    label.place(x=5, y=y)
    return label


def show_message(label, text, ok=False):
# Fill a message label: a green box for success, a red box for an error.
# White text on a solid colored box stays readable on the blue background, and the color
# tells the user at a glance whether it worked.
    
    color = "#1e6b34" if ok else "#8b0000"
    label.configure(text=text, fg_color=color, text_color="white")


def student_dashboard():
    clear_frame()

# Hide the Login / Sign Up tabs while signed in, so the user cannot switch screens by accident.
    login_page_option.place_forget()
    sign_up_page_option.place_forget()

# Signed-in screens need more room than the login screens, so this hides the slogan,
# makes the frame taller, and shows the Home / Menu / Checkout buttons.
    enter_app_mode()

# current_user was saved by handle_login(), so everything on this screen is for the signed-in student.
    heading = ctk.CTkLabel(master=page_frame, text=f"Hello {first_name(current_user)}",
                           font=("Aptos", 22, "bold"), text_color="black")
    heading.place(x=12, y=6)

# Balance card. The number comes from the balances dictionary, so it changes after every order.
    balance_card = make_card(y=48, height=70)
    balance_title = ctk.CTkLabel(master=balance_card, text="MEAL-PLAN BALANCE",
                                 font=("Aptos", 10, "bold"), text_color="black")
    balance_title.place(x=14, y=8)
    balance_value = ctk.CTkLabel(master=balance_card, text=money(balances[current_user]),
                                 font=("Aptos", 26, "bold"), text_color="black")
    balance_value.place(x=14, y=26)

    order_heading = ctk.CTkLabel(master=page_frame, text="Your active order",
                                 font=("Aptos", 14, "bold"), text_color="black")
    order_heading.place(x=12, y=126)

# Active order card. active_order() finds the newest order that is not Complete, if there is one.
    order_card = make_card(y=150, height=96)
    order = active_order(current_user)
    if order is None:
        order_text = "No active orders yet."
    else:
        vendors, places, names = order_summary(order)
        order_text = (f"#{order['id']} – {order['status']}\n"
                      f"{vendors} – {names}\n"
                      f"{places} Pickup - {money(order['total'])}")
    order_label = ctk.CTkLabel(master=order_card, text=order_text, font=("Aptos", 13), text_color="black",
                               justify="left", anchor="w", wraplength=236)
    order_label.place(x=14, y=10)

    menu_button = ctk.CTkButton(master=page_frame, text="Find something to eat",
                                font=("Aptos", 14, "bold"), width=264, height=40, corner_radius=10,
                                text_color="black", fg_color=PANEL, border_width=2, border_color=NAVY,
                                hover_color="#bedbed", command=menu_page)  # opens the menu screen
    menu_button.place(x=8, y=256)

    logout_button = gray_button("Sign out", y=304, command=logout)


def logout():
# "global" is required because we are assigning a new value to a variable that lives
# outside this function. Without it, Python would create a separate local variable.

    global current_user
    current_user = None  # nobody is signed in anymore
    cart.clear()         # an unfinished order is dropped when the user signs out
    hide_nav()           # hide Home / Menu / Checkout
    leave_app_mode()     # bring back the slogan and the shorter frame for the login screens

# Bring the Login / Sign Up tabs back, then return to the login screen.
    login_page_option.place(x=20, y=450)
    sign_up_page_option.place(x=175, y=450)

    switch_option("login")


# 3. Menu, item, checkout, and confirmation screens 

PANEL = "#cfdbe6"   # light card color 
NAVY = "#1a4a63"    # border color 
GRAY = "#6b6b6b"    # the gray buttons 


def enter_app_mode():
# Signed-in mode: hide the slogan (the screens have their own headings), make the frame taller,
# move it up, and show the three bottom buttons.

    subtitle_label.place_forget()
    page_frame.configure(height=370)
    page_frame.place(x=10, y=60)
    show_nav()


def leave_app_mode():
# Login mode: put the slogan and the original frame size and position back.

    page_frame.configure(height=300)
    page_frame.place(x=10, y=135)
    subtitle_label.place(x=10, y=70)


def show_nav():
# Show the three bottom buttons (Home, Menu, Checkout) in the same spot as the Login / Sign Up tabs.

    nav_home.place(x=15, y=450)
    nav_menu.place(x=107, y=450)
    nav_checkout.place(x=200, y=450)


def hide_nav():
    nav_home.place_forget()
    nav_menu.place_forget()
    nav_checkout.place_forget()


def make_card(y, height):
# A rounded light card like the ones in my prototype. 

    card = ctk.CTkFrame(master=page_frame, width=264, height=height, corner_radius=14,
                        border_width=2, border_color=NAVY, fg_color=PANEL)
    card.place(x=8, y=y)
    return card


def gray_button(text, y, command, height=40):
# The wide gray button used in my prototype ("Review order", "Place order", "Sign out", and so on).

    button = ctk.CTkButton(master=page_frame, text=text, font=("Aptos", 14), width=264, height=height,
                           corner_radius=10, border_width=2, border_color=NAVY, fg_color=GRAY,
                           text_color="white", hover_color="#555555", command=command)
    button.place(x=8, y=y)
    return button


def screen_heading(text):
# The big heading at the top of each signed-in screen.

    heading = ctk.CTkLabel(master=page_frame, text=text, font=("Aptos", 22, "bold"), text_color="black")
    heading.place(x=12, y=6)

def handle_add(item_id):

    ok, message = add_to_cart(item_id)

    if ok:
        messagebox.showinfo("Cart", message)
    else:
        messagebox.showerror("Cart", message)

def menu_page():

    clear_frame()

    screen_heading("Find your favorites")

    y = 48

    for item in menu_items:

        card = make_card(y=y, height=84)

        name = ctk.CTkLabel(
            master=card, text=item["item"], font=("Aptos", 14, "bold"), text_color="black"
        )
        name.place(x=18, y=6)

        where = ctk.CTkLabel(master=card, text=f"{item['vendor']} – {item['place']}",
            font=("Aptos", 11), text_color="black"
        )
        where.place(x=18, y=30)

        price = ctk.CTkLabel(master=card, text=money(item["price"]), font=("Aptos", 14, "bold"),
            text_color="black"
        )
        price.place(x=18, y=52)

        add_btn = ctk.CTkButton(master=card, text="Add", width=62, height=28, corner_radius=8,
            border_width=2, border_color=NAVY, fg_color="#3391b8", font=("Aptos", 12),
            command=lambda item_id=item["id"]: handle_add(item_id)
        )

        add_btn.place(x=188, y=46)

        y += 94
      
def item_page(item_id):
# The item screen: name, description, price, and the Review order button.

    clear_frame()
    item = find_item(item_id)
    screen_heading(item["item"])

    desc_card = make_card(y=48, height=84)
    desc = ctk.CTkLabel(master=desc_card, text=item["desc"], font=("Aptos", 16, "bold"),
                        text_color="black", wraplength=236, justify="left", anchor="w")
    desc.place(x=14, y=12)

    price = ctk.CTkLabel(master=page_frame, text=money(item["price"]), font=("Aptos", 24, "bold"),
                         text_color="black")
    price.place(x=12, y=142)

    line_card = make_card(y=186, height=60)
    line = ctk.CTkLabel(master=line_card, text=f"1 {item['item']} = {money(item['price'])}",
                        font=("Aptos", 14), text_color="black")
    line.place(x=14, y=16)

    message_label = make_message_label(y=254)

    def handle_review():
# Runs when Review order is clicked. add_to_cart() decides if it is allowed; this function reacts:
# on success it opens checkout, otherwise it shows the reason in a red box.

        ok, message = add_to_cart(item_id)
        if ok:
            checkout_page()
        else:
            show_message(message_label, message)

    gray_button("Review order", y=290, command=handle_review, height=44)


def checkout_page():
# "Review & Checkout": the cart, the balance math, and the Place order button.

    clear_frame()
    screen_heading("Review & Checkout")

# Card 1: one line per cart item. Clear cart removes everything before the order is placed.
    cart_card = make_card(y=48, height=104)
    if len(cart) == 0:
        empty = ctk.CTkLabel(master=cart_card, text="No items yet.", font=("Aptos", 13), text_color="black")
        empty.place(x=14, y=10)
    row_y = 10
    for item in cart:
        row = ctk.CTkLabel(master=cart_card, text=f"{item['item']} 1 x {money(item['price'])}",
                           font=("Aptos", 13), text_color="black")
        row.place(x=14, y=row_y)
        row_y = row_y + 22

    def handle_clear():
# DELETE: empty the cart, then redraw the screen so it shows the empty cart.

        cart.clear()
        checkout_page()

    clear_btn = ctk.CTkButton(master=cart_card, text="Clear cart", font=("Aptos", 11), width=64, height=24,
                              corner_radius=8, text_color="black", fg_color="#bedbed", border_width=1,
                              border_color=NAVY, hover_color="#a9c9de", command=handle_clear)
    clear_btn.place(x=190, y=72)

# Card 2: the money math. The same cart_total() helper the backend uses gives the total,
# so what the screen shows is always what place_order() really charges.
    balance = balances[current_user]
    total = cart_total()
    math_card = make_card(y=162, height=84)
    rows = [("Meal-Plan balance", money(balance), 8),
            ("Order total", money(total), 30),
            ("Remaining balance", money(round(balance - total, 2)), 52)]
    for label_text, value_text, row_y in rows:
        left = ctk.CTkLabel(master=math_card, text=label_text, font=("Aptos", 13), text_color="black")
        left.place(x=14, y=row_y)
        right = ctk.CTkLabel(master=math_card, text=value_text, font=("Aptos", 13), text_color="black")
        right.place(x=248, y=row_y, anchor="ne")

    message_label = make_message_label(y=254)

    def handle_place():
# Runs when Place order is clicked: check first, and only then move any money.

        ok, error = validate_checkout(current_user)
        if ok:
            confirmation_page(place_order(current_user))
        else:
            show_message(message_label, error)

    gray_button(f"Place order - {money(total)}", y=290, command=handle_place, height=44)


def confirmation_page(order):
# "You're on the list": shows the order that place_order() just saved, plus the new balance.

    clear_frame()
    screen_heading("You’re on the list")
    vendors, places, names = order_summary(order)

    top_card = make_card(y=48, height=84)
    order_number = ctk.CTkLabel(master=top_card, text=f"Order #{order['id']}", font=("Aptos", 16, "bold"),
                                text_color="black")
    order_number.place(x=14, y=10)
    status = ctk.CTkLabel(master=top_card, text=f"{order['status']} – {vendors}", font=("Aptos", 14),
                          text_color="black", wraplength=236, justify="left", anchor="w")
    status.place(x=14, y=38)

    details_card = make_card(y=142, height=112)
    details = ctk.CTkLabel(master=details_card,
                           text=(f"Pickup – {places}\n"
                                 f"Paid from balance - {money(order['total'])}\n"
                                 f"Remaining balance: {money(balances[current_user])}\n"
                                 f"Order: {names}"),
                           font=("Aptos", 13), text_color="black", justify="left", anchor="w", wraplength=236)
    details.place(x=14, y=10)

    gray_button("Browse menu", y=264, command=menu_page)
    gray_button("Sign out", y=310, command=logout)


def login_page(message=""):
# Draw the login screen. An optional green message (such as 'Account created') can be shown.

    clear_frame()

    heading_lb = ctk.CTkLabel(master=page_frame, text='Student Sign In',
                              font=("Aptos", 20, 'bold'), text_color='black')
    heading_lb.place(x=60, y=10)

    email_entry = ctk.CTkEntry(master=page_frame, width=270, height=40,
                               placeholder_text='Email Address',
                               border_color='black', border_width=2,
                               corner_radius=10, fg_color='light gray')
    email_entry.place(x=5, y=60)

    password_entry = ctk.CTkEntry(master=page_frame, width=270, height=40,
                                  placeholder_text='Password', show='*',  # show='*' hides what is typed
                                  border_color='black', border_width=2,
                                  corner_radius=10, fg_color='light gray')
    password_entry.place(x=5, y=110)

    message_label = make_message_label(y=160)
    if message != "":
# The page is rebuilt every time it is shown, so a message from another screen
# has to be passed in and displayed here, or it would be lost.

        show_message(message_label, message, ok=True)

    def handle_login():
# Runs when the Login button is clicked: read the boxes, check them, then react.

# This function is defined inside login_page() on purpose. That lets it "see" the
# entry boxes and the message label above without passing them around.
        
        global current_user, failed_attempts

# .strip() removes accidental spaces and .lower() makes the email case-insensitive,
# so " MAYA@Google.com " still matches the stored lowercase address.
# The password is NOT changed, because passwords are case-sensitive.

        email = email_entry.get().strip().lower()
        password = password_entry.get()

        ok, error = validate_login(email, password)

        if ok:
            current_user = email   # remember who signed in so the dashboard can show it
            failed_attempts = 0    # a good login clears any earlier wrong tries
            student_dashboard()
        elif email == "" or password == "":
# Leaving a box empty is a mistake, not a guess, so it does not use up an attempt.

            show_message(message_label, error)
        else:
# A real wrong guess: count it. Locking after MAX_ATTEMPTS slows down password guessing.

            failed_attempts = failed_attempts + 1
            if failed_attempts >= MAX_ATTEMPTS:
                login_btn.configure(state="disabled")  
                # greys out the button so it cannot be clicked
                show_message(message_label, "Too many attempts. Reopen the app.")
            else:
                show_message(message_label, f"{error} {MAX_ATTEMPTS - failed_attempts} left.")

    login_btn = ctk.CTkButton(master=page_frame, text="Login", font=("Aptos", 13),
                              width=200, height=40, text_color="white",
                              corner_radius=10,
                              hover=False,
                              fg_color="dark blue",
                              command=handle_login)  
# command= tells the button what to run when clicked

    login_btn.place(x=40, y=240)

# Switching to Sign Up and back rebuilds this page with a fresh, enabled button.
# failed_attempts is a global, so it remembers the lock; this check re-applies it.

    if failed_attempts >= MAX_ATTEMPTS:
        login_btn.configure(state="disabled")
        show_message(message_label, "Too many attempts. Reopen the app.")


def signup_page():
# Draw the sign-up screen.

    clear_frame()

    heading_lb = ctk.CTkLabel(master=page_frame, text='Student Sign Up',
                              font=("Aptos", 20, 'bold'), text_color='black')
    heading_lb.place(x=60, y=10)

    email_entry = ctk.CTkEntry(master=page_frame, width=270, height=40,
                               placeholder_text='Email Address',
                               border_color='black', border_width=2,
                               corner_radius=10, fg_color='light gray')
    email_entry.place(x=5, y=60)

    password_entry = ctk.CTkEntry(master=page_frame, width=270, height=40,
                                  placeholder_text='Password', show='*',
                                  border_color='black', border_width=2,
                                  corner_radius=10, fg_color='light gray')
    password_entry.place(x=5, y=110)

    confirm_password_entry = ctk.CTkEntry(master=page_frame, width=270, height=40,
                                          placeholder_text='Confirm Password', show='*',
                                          border_color='black', border_width=2,
                                          corner_radius=10, fg_color='light gray')
    confirm_password_entry.place(x=5, y=160)

    message_label = make_message_label(y=205)

    def handle_signup():
# Runs when the Sign Up button is clicked: check the boxes, then save the new account.
# Like handle_login(), it sits inside its screen function so it can use the boxes above.
# Same cleanup as login so the stored email is always lowercase with no stray spaces.

        email = email_entry.get().strip().lower()
        password = password_entry.get()
        confirm = confirm_password_entry.get()

        ok, error = validate_signup(email, password, confirm)

        if ok:
# CREATE: adding a new key to the dictionary is how this prototype "saves" an account.
# It only lasts while the program runs, because there is no database yet.

            users[email] = password
            balances[email] = NEW_ACCOUNT_BALANCE  # new accounts need a balance to place orders
# Send the user back to the login screen with a success message.

            switch_option("login", "Account created. Please log in.")
        else:
            show_message(message_label, error)

    sign_up_btn = ctk.CTkButton(master=page_frame, text="Sign Up", font=("Aptos", 13),
                                width=200, height=40, text_color="white", corner_radius=10,
                                hover=False, fg_color="dark blue",
                                command=handle_signup)
    sign_up_btn.place(x=40, y=240)


def switch_option(switch_to, message=""):
   #Highlight the chosen tab and draw its screen. 'message' is passed on to the login screen.
    if switch_to == 'login':
        login_page_option.configure(fg_color='#bedbed', text_color='black')   # active tab: light
        sign_up_page_option.configure(fg_color='#bcbcbc', text_color='white') # inactive tab: gray
        login_page(message)
    else:
        sign_up_page_option.configure(fg_color='#bedbed', text_color='black')
        login_page_option.configure(fg_color='#bcbcbc', text_color='white')
        signup_page()


# The two tabs at the bottom of the window. lambda lets us hand the button a function that
# calls switch_option with a specific choice when the button is clicked.

login_page_option = ctk.CTkButton(master=root, text='Login',
                                  font=('Bold', 15), text_color='white',
                                  width=105, height=40, fg_color='gray',
                                  corner_radius=10, border_width=2,
                                  border_color='black', hover=False,
                                  command=lambda: switch_option(switch_to='login'))
login_page_option.place(x=20, y=450)

sign_up_page_option = ctk.CTkButton(master=root, text='Sign Up',
                                    font=('Bold', 15), text_color='white',
                                    width=105, height=40, fg_color='gray',
                                    corner_radius=10, border_width=2,
                                    border_color='black', hover=False,
                                    command=lambda: switch_option(switch_to='sign_up'))
sign_up_page_option.place(x=175, y=450)

# The three bottom buttons for signed-in students. They are created here but stay hidden
# until show_nav() places them, so the Login / Sign Up tabs and these buttons never overlap.
# Each button's command is the screen it opens.

nav_home = ctk.CTkButton(master=root, text="Home", font=("Aptos", 12, "bold"), text_color="black",
                         width=85, height=40, fg_color=PANEL, hover_color="#bedbed", corner_radius=10,
                         border_width=2, border_color=NAVY, command=student_dashboard)

nav_menu = ctk.CTkButton(master=root, text="Menu", font=("Aptos", 12, "bold"), text_color="black",
                         width=85, height=40, fg_color=PANEL, hover_color="#bedbed", corner_radius=10,
                         border_width=2, border_color=NAVY, command=menu_page)

nav_checkout = ctk.CTkButton(master=root, text="Checkout", font=("Aptos", 12, "bold"), text_color="black",
                             width=85, height=40, fg_color=PANEL, hover_color="#bedbed", corner_radius=10,
                             border_width=2, border_color=NAVY, command=checkout_page)

switch_option('login')  # start on the login screen

# This guard means mainloop() only runs when you start this file directly.
# Importing the file (for example, to test the functions) will not open a window loop.

if __name__ == "__main__":
    root.mainloop()
