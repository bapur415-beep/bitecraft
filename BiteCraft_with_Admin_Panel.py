"""BiteCraft - food ordering website. Pure Python, nothing to install.

How to use: open this file in VS Code and press Run (or: python bitecraft.py).
Your browser opens automatically. Press Ctrl+C in the terminal to stop.
Orders are saved next to this file in bitecraft.db.
"""
import html
import json
import os
import secrets
import socket
import sqlite3
import threading
import time
import webbrowser
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bitecraft.db")
GST_RATE = 0.05
DELIVERY_FEE = 30
FREE_DELIVERY_OVER = 500
ADMIN_PASSWORD = "admin123"  # Change this demo password before presenting
STATUSES = ["Received", "Preparing", "On the way", "Delivered"]

CATEGORIES = ["Curries", "Biryani", "Breads", "Tandoor", "South Indian", "Street Food",
              "Burgers", "Pizza", "Bowls", "Sides", "Drinks", "Desserts"]
MENU = [
    (1, "Smash Classic", "Burgers", 249, "Two smashed patties, cheddar, pickles, house sauce.", "🍔", False),
    (2, "Paneer Tikka Burger", "Burgers", 219, "Charred paneer, mint mayo, onion rings in a brioche bun.", "🍔", True),
    (3, "Crispy Chicken Stack", "Burgers", 239, "Buttermilk fried chicken, slaw, hot honey.", "🍗", False),
    (4, "Margherita", "Pizza", 299, "San Marzano tomato, fresh mozzarella, basil.", "🍕", True),
    (5, "Pepperoni Blaze", "Pizza", 379, "Double pepperoni, chilli oil, mozzarella.", "🍕", False),
    (6, "Farmhouse Veg", "Pizza", 349, "Mushroom, capsicum, olives, sweet corn, onion.", "🍕", True),
    (7, "Teriyaki Chicken Bowl", "Bowls", 289, "Sticky chicken, rice, edamame, pickled carrot.", "🍱", False),
    (8, "Burrito Bowl", "Bowls", 269, "Rice, black beans, corn salsa, guacamole, jalapeños.", "🥗", True),
    (9, "Masala Fries", "Sides", 119, "Skin-on fries tossed in chaat masala.", "🍟", True),
    (10, "Garlic Bread", "Sides", 99, "Toasted with garlic butter and herbs.", "🥖", True),
    (11, "Chicken Wings (6)", "Sides", 189, "Smoky BBQ glaze, ranch dip.", "🍗", False),
    (12, "Fresh Lime Soda", "Drinks", 69, "Sweet, salted or mixed. Served over ice.", "🥤", True),
    (13, "Cold Coffee", "Drinks", 129, "Slow-brewed, milk, a touch of vanilla.", "🧋", True),
    (14, "Mango Lassi", "Drinks", 109, "Thick, chilled, with a pinch of cardamom.", "🥭", True),
    (15, "Molten Choco Cake", "Desserts", 149, "Warm centre, served with vanilla ice cream.", "🍫", True),
    (16, "Brownie Sundae", "Desserts", 169, "Fudge brownie, ice cream, hot chocolate sauce.", "🍨", True),
    # Indian
    (17, "Butter Chicken", "Curries", 329, "Tandoori chicken in a creamy tomato-butter gravy.", "🍛", False),
    (18, "Paneer Butter Masala", "Curries", 289, "Soft paneer cubes in a rich, mildly sweet tomato gravy.", "🍛", True),
    (19, "Dal Makhani", "Curries", 239, "Black lentils slow-cooked overnight with cream and butter.", "🍲", True),
    (20, "Chole Masala", "Curries", 199, "Punjabi-style spiced chickpeas with onion and amchur.", "🍲", True),
    (21, "Kadai Chicken", "Curries", 319, "Chicken tossed with peppers in a roasted kadai masala.", "🍛", False),
    (22, "Hyderabadi Chicken Biryani", "Biryani", 349, "Dum-cooked basmati, marinated chicken, saffron, raita.", "🍚", False),
    (23, "Veg Dum Biryani", "Biryani", 279, "Seasonal vegetables layered with fragrant basmati, raita.", "🍚", True),
    (24, "Jeera Rice", "Biryani", 119, "Basmati rice tempered with cumin and ghee.", "🍚", True),
    (25, "Butter Naan", "Breads", 49, "Tandoor-baked, brushed with butter.", "🫓", True),
    (26, "Garlic Naan", "Breads", 59, "Tandoor naan with garlic and coriander.", "🫓", True),
    (27, "Aloo Paratha (2)", "Breads", 109, "Stuffed whole-wheat parathas with curd and pickle.", "🫓", True),
    (28, "Pav Bhaji", "Street Food", 169, "Buttery mashed vegetable bhaji with toasted pav.", "🍛", True),
    (29, "Samosa Chaat", "Street Food", 109, "Crushed samosas with chole, yogurt and chutneys.", "🥟", True),
    (30, "Vada Pav (2)", "Street Food", 79, "Mumbai-style potato fritters in pav with garlic chutney.", "🍔", True),
    (31, "Pani Puri (8)", "Street Food", 89, "Crisp puris with spiced mint water and potato filling.", "🥙", True),
    (32, "Masala Chai", "Drinks", 49, "Ginger-cardamom tea simmered with milk.", "☕", True),
    (33, "Sweet Lassi", "Drinks", 99, "Thick chilled curd drink, topped with malai.", "🥛", True),
    (34, "Gulab Jamun (2)", "Desserts", 89, "Warm milk dumplings in cardamom sugar syrup.", "🍮", True),
    (35, "Rasmalai (2)", "Desserts", 129, "Soft paneer discs in chilled saffron milk.", "🍮", True),
    (36, "Jalebi with Rabri", "Desserts", 139, "Hot crisp jalebis with thickened sweet milk.", "🍥", True),
    (37, "Chicken Tikka (6)", "Tandoor", 279, "Yogurt-marinated chicken charred in the tandoor, mint chutney.", "🍢", False),
    (38, "Paneer Tikka (6)", "Tandoor", 249, "Spiced paneer, peppers and onion grilled on skewers.", "🍢", True),
    (39, "Tandoori Chicken (Half)", "Tandoor", 299, "Bone-in chicken, red chilli and kasuri methi marinade.", "🍗", False),
    (40, "Hara Bhara Kebab (4)", "Tandoor", 199, "Spinach, peas and potato patties, pan-seared.", "🥙", True),
    (41, "Masala Dosa", "South Indian", 139, "Crisp rice crepe with spiced potato, sambar and chutneys.", "🥞", True),
    (42, "Idli Sambar (3)", "South Indian", 99, "Steamed rice cakes with sambar and coconut chutney.", "🍘", True),
    (43, "Medu Vada (2)", "South Indian", 89, "Crisp lentil doughnuts with sambar and chutney.", "🍩", True),
    (44, "Uttapam", "South Indian", 129, "Thick rice pancake topped with onion, tomato and chilli.", "🥞", True),
    (45, "Filter Coffee", "Drinks", 59, "South Indian decoction coffee with frothy hot milk.", "☕", True),
]
ITEMS = {m[0]: dict(id=m[0], name=m[1], cat=m[2], price=m[3], desc=m[4], emoji=m[5], veg=m[6])
         for m in MENU}
SESSIONS = {}  # session id -> {"cart": {item_id: qty}, "flash": ""}
esc = html.escape

CSS = r''':root{--bg:#eef3ea;--card:#fbfdf8;--ink:#12372a;--muted:#5b7267;--chili:#e4412b;--butter:#f6c945;--line:#cfdac8;
--head:'Bricolage Grotesque',Georgia,serif;--body:'DM Sans',system-ui,sans-serif}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.55 var(--body)}
a{color:inherit}.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
:focus-visible{outline:3px solid var(--chili);outline-offset:2px}
header.top{background:var(--ink);color:#fff}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;height:64px}
.logo{font:800 26px var(--head);text-decoration:none;letter-spacing:-.02em}
.logo b{color:var(--butter);font-weight:800}
.cartlink{background:var(--butter);color:var(--ink);text-decoration:none;font-weight:700;padding:8px 16px;border-radius:999px}
.cartlink span{background:var(--ink);color:var(--butter);border-radius:999px;padding:1px 9px;margin-left:6px;font-size:14px}
.hero{background:var(--ink);color:#fff;padding:36px 0 56px}
.hero h1{font:800 clamp(44px,9vw,104px)/.92 var(--head);letter-spacing:-.04em;margin:0 0 18px;max-width:11ch}
.hero p{color:#c4d6cb;max-width:46ch;margin:0 0 24px;font-size:18px}
.search{display:flex;gap:8px;max-width:520px}
.search input{flex:1}
input,textarea,select{font:inherit;color:var(--ink);background:#fff;border:2px solid var(--line);border-radius:10px;padding:11px 14px;width:100%}
input:focus,textarea:focus{border-color:var(--ink);outline:none}
.btn{font:700 16px var(--body);background:var(--chili);color:#fff;border:0;border-radius:10px;padding:11px 20px;cursor:pointer;text-decoration:none;display:inline-block}
.btn:hover{filter:brightness(.92)}.btn.alt{background:var(--ink)}.btn.ghost{background:transparent;color:var(--ink);border:2px solid var(--ink)}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:28px 0 8px}
.chip{padding:7px 16px;border-radius:999px;border:2px solid var(--ink);text-decoration:none;font-weight:500}
.chip.on{background:var(--ink);color:#fff}
.flash{background:var(--butter);padding:10px 0;font-weight:500}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px;margin:20px 0 60px}
.dish{background:var(--card);border:2px solid var(--line);border-radius:14px;padding:18px;display:flex;flex-direction:column}
.dish .em{font-size:54px;line-height:1}.dish h3{font:800 21px var(--head);margin:10px 0 4px;letter-spacing:-.01em}
.dish p{color:var(--muted);margin:0 0 14px;font-size:15px;flex:1}
.dish .row{display:flex;justify-content:space-between;align-items:center}
.price{font:800 22px var(--head)}
.dot{display:inline-block;width:12px;height:12px;border:2px solid #1f8a4c;border-radius:3px;position:relative;margin-right:6px;vertical-align:middle}
.dot::after{content:"";position:absolute;inset:2px;background:#1f8a4c;border-radius:50%}
.dot.nv{border-color:var(--chili)}.dot.nv::after{background:var(--chili)}
h1.page{font:800 clamp(34px,6vw,56px)/1 var(--head);letter-spacing:-.03em;margin:36px 0 20px}
.panel{background:var(--card);border:2px solid var(--line);border-radius:14px;padding:20px;margin-bottom:60px}
.line{display:flex;align-items:center;gap:14px;padding:14px 0;border-bottom:1px solid var(--line)}
.line .nm{flex:1;font-weight:700}.line small{display:block;color:var(--muted);font-weight:400}
.qty{display:flex;align-items:center;gap:8px}.qty button{width:32px;height:32px;border-radius:8px;border:2px solid var(--ink);background:#fff;font-size:18px;cursor:pointer}
.sum{display:flex;justify-content:space-between;padding:5px 0}.sum.t{font:800 24px var(--head);border-top:2px solid var(--ink);margin-top:8px;padding-top:12px}
.two{display:grid;grid-template-columns:1.4fr 1fr;gap:24px;align-items:start}
@media(max-width:760px){.two{grid-template-columns:1fr}}
label{font-weight:700;display:block;margin:14px 0 6px}.err{color:var(--chili);font-size:14px;margin-top:4px}
.track{list-style:none;padding:0;margin:20px 0;display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.track li{border-top:6px solid var(--line);padding-top:8px;color:var(--muted);font-weight:500}
.track li.done{border-color:var(--ink);color:var(--ink)}.track li.now{border-color:var(--chili);color:var(--chili);font-weight:700}
.code{font:800 18px var(--head);background:var(--butter);padding:3px 12px;border-radius:8px;display:inline-block}
.empty{padding:40px 0;text-align:center;color:var(--muted)}
footer{border-top:2px solid var(--line);padding:24px 0;color:var(--muted);font-size:14px}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}'''


# ---------------------------------------------------------------- helpers
def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS orders (
            code TEXT PRIMARY KEY, name TEXT, phone TEXT, address TEXT, note TEXT,
            items TEXT, subtotal INTEGER, tax INTEGER, delivery INTEGER,
            total INTEGER, created REAL, status TEXT NOT NULL DEFAULT 'Received')""")
        # Upgrade an older BiteCraft database without deleting existing orders.
        columns = {row[1] for row in c.execute("PRAGMA table_info(orders)").fetchall()}
        if "status" not in columns:
            c.execute("ALTER TABLE orders ADD COLUMN status TEXT NOT NULL DEFAULT 'Received'")


def cart_summary(s):
    lines, subtotal = [], 0
    for iid, qty in s["cart"].items():
        item = ITEMS.get(iid)
        if item and qty > 0:
            subtotal += item["price"] * qty
            lines.append(dict(item=item, qty=qty, total=item["price"] * qty))
    tax = round(subtotal * GST_RATE)
    delivery = 0 if (subtotal == 0 or subtotal >= FREE_DELIVERY_OVER) else DELIVERY_FEE
    return dict(lines=lines, subtotal=subtotal, tax=tax, delivery=delivery,
                total=subtotal + tax + delivery, count=sum(l["qty"] for l in lines))


def page(s, title, body, refresh=False):
    n = cart_summary(s)["count"]
    msg = s.pop("flash", "")
    flash = f'<div class="flash" role="status"><div class="wrap">{esc(msg)}</div></div>' if msg else ""
    meta = '<meta http-equiv="refresh" content="10">' if refresh else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{meta}
<title>{esc(title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,800&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="top"><div class="wrap"><a class="logo" href="/">Bite<b>Craft</b></a>
<div style="display:flex;align-items:center;gap:10px">
<a class="cartlink" href="/cart">Cart<span>{n}</span></a>
<a class="cartlink" href="/admin">Admin</a></div></div></header>{flash}{body}
<footer><div class="wrap">BiteCraft. Demo project: no real orders or payments are processed.</div></footer>
</body></html>"""


def summary_html(c):
    d = f"₹{c['delivery']}" if c["delivery"] else "Free"
    return (f'<div class="sum"><span>Subtotal</span><span>₹{c["subtotal"]}</span></div>'
            f'<div class="sum"><span>GST (5%)</span><span>₹{c["tax"]}</span></div>'
            f'<div class="sum"><span>Delivery</span><span>{d}</span></div>'
            f'<div class="sum t"><span>Total</span><span>₹{c["total"]}</span></div>')


def menu_url(**kw):
    q = {k: v for k, v in kw.items() if v}
    return "/?" + urlencode(q) if q else "/"


# ------------------------------------------------------------------ pages
def menu_page(s, params):
    cat = params.get("cat", [""])[0]
    q = params.get("q", [""])[0].strip()
    veg = params.get("veg", [""])[0] == "1"
    items = [i for i in ITEMS.values()
             if (not cat or i["cat"] == cat) and (not veg or i["veg"])
             and (not q or q.lower() in i["name"].lower() or q.lower() in i["desc"].lower())]
    chips = f'<a class="chip {"" if cat else "on"}" href="{menu_url(q=q, veg="1" if veg else "")}">All</a>'
    for c in CATEGORIES:
        chips += (f'<a class="chip {"on" if c == cat else ""}" '
                  f'href="{esc(menu_url(cat=c, q=q, veg="1" if veg else ""))}">{esc(c)}</a>')
    chips += (f'<a class="chip {"on" if veg else ""}" href="{esc(menu_url(cat=cat, q=q, veg="" if veg else "1"))}">'
              f'<span class="dot"></span>Veg only</a>')
    cards = ""
    for i in items:
        cards += (f'<article class="dish"><div class="em" aria-hidden="true">{i["emoji"]}</div>'
                  f'<h3><span class="dot {"" if i["veg"] else "nv"}" title="{"Vegetarian" if i["veg"] else "Non-vegetarian"}"></span>{esc(i["name"])}</h3>'
                  f'<p>{esc(i["desc"])}</p><div class="row"><span class="price">₹{i["price"]}</span>'
                  f'<form method="post" action="/add/{i["id"]}"><button class="btn" type="submit">Add to cart</button></form></div></article>')
    grid = (f'<div class="grid">{cards}</div>' if cards else
            '<div class="empty"><p>No dishes match that. Try another word or clear the filters.</p>'
            '<a class="btn ghost" href="/">Show full menu</a></div>')
    c = cart_summary(s)
    bar = (f'<p style="margin-bottom:60px"><a class="btn alt" href="/cart">View cart: {c["count"]} '
           f'item{"s" if c["count"] != 1 else ""}, ₹{c["subtotal"]}</a></p>') if c["count"] else ""
    hidden = (f'<input type="hidden" name="cat" value="{esc(cat)}">' if cat else "") + \
             ('<input type="hidden" name="veg" value="1">' if veg else "")
    body = f"""<section class="hero"><div class="wrap"><h1>Made when you order it.</h1>
<p>Indian classics, burgers, pizzas and bowls cooked fresh and delivered in about 30 minutes. Free delivery over ₹{FREE_DELIVERY_OVER}.</p>
<form class="search" method="get" role="search"><input type="search" name="q" value="{esc(q)}" placeholder="Search dishes, e.g. paneer" aria-label="Search dishes">{hidden}
<button class="btn" type="submit">Search</button></form></div></section>
<main class="wrap"><nav class="chips" aria-label="Categories">{chips}</nav>{grid}{bar}</main>"""
    return page(s, "BiteCraft", body)


def cart_page(s):
    c = cart_summary(s)
    if not c["lines"]:
        return page(s, "Your cart - BiteCraft", '<main class="wrap"><h1 class="page">Your cart</h1><div class="empty">'
                    '<p>Your cart is empty. Pick something from the menu.</p><a class="btn" href="/">Browse menu</a></div></main>')
    rows = ""
    for l in c["lines"]:
        i = l["item"]
        rows += (f'<div class="line"><div class="nm">{i["emoji"]} {esc(i["name"])}<small>₹{i["price"]} each</small></div>'
                 f'<form class="qty" method="post" action="/update/{i["id"]}">'
                 f'<button name="delta" value="-1" aria-label="Remove one {esc(i["name"])}">−</button><strong>{l["qty"]}</strong>'
                 f'<button name="delta" value="1" aria-label="Add one {esc(i["name"])}">+</button></form>'
                 f'<strong style="min-width:64px;text-align:right">₹{l["total"]}</strong></div>')
    more = (f'<p style="color:var(--muted);font-size:14px">Add ₹{FREE_DELIVERY_OVER - c["subtotal"]} more for free delivery.</p>'
            if c["subtotal"] < FREE_DELIVERY_OVER else "")
    body = (f'<main class="wrap"><h1 class="page">Your cart</h1><div class="two"><div class="panel">{rows}</div>'
            f'<div class="panel">{summary_html(c)}{more}<a class="btn" style="width:100%;text-align:center" href="/checkout">Go to checkout</a></div></div></main>')
    return page(s, "Your cart - BiteCraft", body)


def checkout_page(s, form, errors):
    c = cart_summary(s)

    def err(k):
        return f'<div class="err">{esc(errors[k])}</div>' if k in errors else ""
    items = "".join(f'<div class="sum"><span>{l["qty"]} × {esc(l["item"]["name"])}</span><span>₹{l["total"]}</span></div>'
                    for l in c["lines"])
    body = f"""<main class="wrap"><h1 class="page">Checkout</h1><div class="two">
<form class="panel" method="post" action="/checkout" novalidate>
<label for="name">Full name</label><input id="name" name="name" value="{esc(form['name'])}" autocomplete="name">{err('name')}
<label for="phone">Phone number</label><input id="phone" name="phone" value="{esc(form['phone'])}" inputmode="tel" autocomplete="tel">{err('phone')}
<label for="address">Delivery address</label><textarea id="address" name="address" rows="3">{esc(form['address'])}</textarea>{err('address')}
<label for="note">Note for the kitchen (optional)</label><input id="note" name="note" value="{esc(form['note'])}">
<p style="color:var(--muted);font-size:14px">Payment: cash on delivery.</p>
<button class="btn" type="submit">Place order: ₹{c['total']}</button></form>
<div class="panel"><strong>Your order</strong>{items}<hr style="border:0;border-top:1px solid var(--line)">{summary_html(c)}</div></div></main>"""
    return page(s, "Checkout - BiteCraft", body)


def order_page(s, code):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        o = conn.execute("SELECT * FROM orders WHERE code = ?", (code,)).fetchone()
    if not o:
        return None
    current_status = o["status"] if "status" in o.keys() else "Received"
    step = STATUSES.index(current_status) if current_status in STATUSES else 0
    track = "".join(f'<li class="{"now" if i == step else ("done" if i < step else "")}">{t}</li>'
                    for i, t in enumerate(STATUSES))
    items = "".join(f'<div class="sum"><span>{i["qty"]} × {esc(i["name"])}</span><span>₹{i["total"]}</span></div>'
                    for i in json.loads(o["items"]))
    first = esc(o["name"].split()[0])
    head = "Delivered. Enjoy!" if step == 3 else f"We are on it, {first}."
    d = f"₹{o['delivery']}" if o["delivery"] else "Free"
    note = f'<p style="color:var(--muted)">Note: {esc(o["note"])}</p>' if o["note"] else ""
    body = f"""<main class="wrap"><h1 class="page">{head}</h1>
<p>Order <span class="code">{esc(o['code'])}</span> &nbsp;Bookmark this page to check progress.</p>
<ol class="track">{track}</ol><div class="two"><div class="panel"><strong>Items</strong>{items}
<div class="sum"><span>GST</span><span>₹{o['tax']}</span></div><div class="sum"><span>Delivery</span><span>{d}</span></div>
<div class="sum t"><span>Total (cash)</span><span>₹{o['total']}</span></div></div>
<div class="panel"><strong>Delivering to</strong><p>{esc(o['name'])}<br>{esc(o['phone'])}<br>{esc(o['address'])}</p>{note}
<a class="btn ghost" href="/">Order more</a></div></div></main>"""
    return page(s, f"Order {o['code']} - BiteCraft", body, refresh=step < 3)



def admin_login_page(s, error=""):
    message = f'<p class="err">{esc(error)}</p>' if error else ""
    body = f"""<main class="wrap"><h1 class="page">Admin Login</h1>
    <div class="panel" style="max-width:480px">
    <p>Sign in to manage BiteCraft customer orders.</p>{message}
    <form method="post" action="/admin/login">
    <label for="password">Admin password</label>
    <input id="password" name="password" type="password" required>
    <p><button class="btn" type="submit">Login</button></p>
    </form></div></main>"""
    return page(s, "Admin Login - BiteCraft", body)


def admin_page(s):
    if not s.get("admin"):
        return admin_login_page(s)
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        orders = conn.execute("SELECT * FROM orders ORDER BY created DESC").fetchall()

    rows = ""
    for o in orders:
        items = ", ".join(
            f'{int(item["qty"])} × {esc(item["name"])}'
            for item in json.loads(o["items"])
        )
        options = "".join(
            f'<option value="{esc(status)}" {"selected" if status == o["status"] else ""}>{esc(status)}</option>'
            for status in STATUSES
        )
        rows += f"""<tr>
        <td><strong>{esc(o["code"])}</strong><br><small>{time.strftime("%d-%m-%Y %I:%M %p", time.localtime(o["created"]))}</small></td>
        <td>{esc(o["name"])}<br>{esc(o["phone"])}<br>{esc(o["address"])}</td>
        <td>{items}</td><td><strong>₹{o["total"]}</strong></td>
        <td><form method="post" action="/admin/status/{esc(o["code"])}">
        <select name="status">{options}</select>
        <button class="btn" style="margin-top:6px" type="submit">Update</button></form></td>
        </tr>"""
    if not rows:
        rows = '<tr><td colspan="5">No orders have been placed yet.</td></tr>'

    body = f"""<main class="wrap"><h1 class="page">Admin Dashboard</h1>
    <p>Manage customer orders and update their delivery status.</p>
    <p><a class="btn alt" href="/admin/logout">Logout</a></p>
    <div class="panel" style="overflow-x:auto">
    <table style="width:100%;border-collapse:collapse;min-width:760px">
    <thead><tr><th align="left">Order</th><th align="left">Customer</th>
    <th align="left">Items</th><th align="left">Total</th><th align="left">Order Status</th></tr></thead>
    <tbody>{rows}</tbody></table></div></main>"""
    return page(s, "Admin Dashboard - BiteCraft", body)


def not_found(s):
    return page(s, "Not found - BiteCraft", '<main class="wrap"><div class="empty"><h1 class="page">Page not found</h1>'
                '<p>That page does not exist or the order code is wrong.</p><a class="btn" href="/">Back to the menu</a></div></main>')


# ----------------------------------------------------------------- server
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # keep the terminal quiet

    def session(self):
        self.new_sid = None
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        sid = cookie["sid"].value if "sid" in cookie else None
        if sid not in SESSIONS:
            sid = self.new_sid = secrets.token_hex(16)
            SESSIONS[sid] = {"cart": {}, "flash": "", "admin": False}
        return SESSIONS[sid]

    def _cookie_header(self):
        if self.new_sid:
            self.send_header("Set-Cookie", f"sid={self.new_sid}; Path=/; HttpOnly; SameSite=Lax")

    def send_page(self, body, status=200):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self._cookie_header()
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, url):
        self.send_response(303)
        self.send_header("Location", url)
        self.send_header("Content-Length", "0")
        self._cookie_header()
        self.end_headers()

    def do_GET(self):
        s = self.session()
        u = urlparse(self.path)
        parts = u.path.strip("/").split("/")
        if u.path == "/":
            self.send_page(menu_page(s, parse_qs(u.query)))
        elif u.path == "/cart":
            self.send_page(cart_page(s))
        elif u.path == "/checkout":
            if not cart_summary(s)["lines"]:
                s["flash"] = "Your cart is empty. Add something tasty first."
                return self.redirect("/")
            self.send_page(checkout_page(s, dict(name="", phone="", address="", note=""), {}))
        elif parts[0] == "order" and len(parts) == 2:
            body = order_page(s, parts[1])
            self.send_page(body or not_found(s), 200 if body else 404)
        elif u.path == "/admin":
            self.send_page(admin_page(s))
        elif u.path == "/admin/logout":
            s["admin"] = False
            s["flash"] = "You have been logged out."
            self.redirect("/")
        else:
            self.send_page(not_found(s), 404)

    def do_POST(self):
        s = self.session()
        length = int(self.headers.get("Content-Length", 0) or 0)
        form = {k: v[0] for k, v in parse_qs(self.rfile.read(length).decode("utf-8")).items()}
        path = urlparse(self.path).path
        parts = path.strip("/").split("/")
        if path == "/admin/login":
            if form.get("password", "") == ADMIN_PASSWORD:
                s["admin"] = True
                s["flash"] = "Admin login successful."
                return self.redirect("/admin")
            return self.send_page(admin_login_page(s, "Incorrect admin password."), 401)
        if parts[0] == "admin" and len(parts) == 3 and parts[1] == "status":
            if not s.get("admin"):
                return self.redirect("/admin")
            code = parts[2]
            status = form.get("status", "")
            if status not in STATUSES:
                return self.redirect("/admin")
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("UPDATE orders SET status = ? WHERE code = ?", (status, code))
            s["flash"] = f"Order {code} status updated to {status}."
            return self.redirect("/admin")
        if parts[0] in ("add", "update") and len(parts) == 2 and parts[1].isdigit() and int(parts[1]) in ITEMS:
            iid = int(parts[1])
            if parts[0] == "add":
                s["cart"][iid] = min(s["cart"].get(iid, 0) + 1, 20)
                s["flash"] = f"{ITEMS[iid]['name']} added to your order."
                ref = urlparse(self.headers.get("Referer", "/"))
                return self.redirect((ref.path or "/") + ("?" + ref.query if ref.query else ""))
            try:
                qty = min(s["cart"].get(iid, 0) + int(form.get("delta", 0)), 20)
            except ValueError:
                qty = s["cart"].get(iid, 0)
            if qty <= 0:
                s["cart"].pop(iid, None)
            else:
                s["cart"][iid] = qty
            return self.redirect("/cart")
        if path == "/checkout":
            c = cart_summary(s)
            if not c["lines"]:
                return self.redirect("/")
            f = {k: form.get(k, "").strip() for k in ("name", "phone", "address", "note")}
            errors = {}
            if len(f["name"]) < 2:
                errors["name"] = "Enter your name."
            if sum(ch.isdigit() for ch in f["phone"]) < 10:
                errors["phone"] = "Enter a phone number with at least 10 digits."
            if len(f["address"]) < 10:
                errors["address"] = "Enter a full delivery address (house, street, area)."
            if errors:
                return self.send_page(checkout_page(s, f, errors))
            code = "BC-" + secrets.token_hex(3).upper()
            snap = [dict(name=l["item"]["name"], qty=l["qty"], total=l["total"]) for l in c["lines"]]
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("INSERT INTO orders (code, name, phone, address, note, items, subtotal, tax, delivery, total, created) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                             (code, f["name"], f["phone"], f["address"], f["note"], json.dumps(snap),
                              c["subtotal"], c["tax"], c["delivery"], c["total"], time.time()))
            s["cart"] = {}
            return self.redirect(f"/order/{code}")
        self.send_page(not_found(s), 404)


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # on Windows this would let two servers share a port


def lan_ip():
    """Laptop's address on the local Wi-Fi (None if it can't be found)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as t:
            t.connect(("10.255.255.255", 1))  # no data is sent
            return t.getsockname()[0]
    except OSError:
        return None


def main():
    init_db()
    server = None
    for port in [int(os.environ.get("PORT", 5000))]:
        try:
            server = Server(("0.0.0.0", port), Handler)
            break
        except OSError:
            continue
    if not server:
        print("Could not find a free port between 5000 and 5010.")
        return
    url = f"http://127.0.0.1:{port}"
    print(f"BiteCraft is running at {url}  (press Ctrl+C to stop)")
    ip = lan_ip()
    if ip:
        print(f"On your phone (same Wi-Fi), open: http://{ip}:{port}")
    threading.Timer(0.8, webbrowser.open, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBiteCraft stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
