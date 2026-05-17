import requests
import time

TOKEN = "8889558484:AAGa2ps3yrApoZjLBaHwbA9ij0g07p0qbhE"
URL = f"https://api.telegram.org/bot{TOKEN}"

orders = {}
SHIPPING_FEE = 50
FREE_SHIPPING = 500

PRODUCTS = {
    "1": {"name": "สินค้า A", "price": 199},
    "2": {"name": "สินค้า B", "price": 299},
    "3": {"name": "สินค้า C", "price": 399},
}

def get_updates(offset=None):
    r = requests.get(f"{URL}/getUpdates", params={"offset": offset, "timeout": 30})
    return r.json()

def send(chat_id, text):
    requests.post(f"{URL}/sendMessage", json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})

def handle(chat_id, text, name):
    state = orders.get(chat_id, {}).get("state", "start")
    if text in ["/start", "สวัสดี", "สนใจ", "สนใจครับ", "สนใจค่ะ"]:
        orders[chat_id] = {"state": "choose_product"}
        send(chat_id, f"สวัสดีครับคุณ {name}! 😊\n\n1️⃣ สินค้า A - 199 บาท\n2️⃣ สินค้า B - 299 บาท\n3️⃣ สินค้า C - 399 บาท\n\nพิมพ์เลข 1, 2 หรือ 3 ครับ")
    elif state == "choose_product" and text in PRODUCTS:
        orders[chat_id]["product"] = PRODUCTS[text]
        orders[chat_id]["state"] = "choose_qty"
        send(chat_id, f"เลือก *{PRODUCTS[text]['name']}* แล้วครับ\n\nรับกี่ชิ้นดีครับ?")
    elif state == "choose_qty" and text.isdigit():
        qty = int(text)
        product = orders[chat_id]["product"]
        subtotal = product["price"] * qty
        shipping = 0 if subtotal >= FREE_SHIPPING else SHIPPING_FEE
        total = subtotal + shipping
        orders[chat_id].update({"qty": qty, "subtotal": subtotal, "shipping": shipping, "total": total, "state": "choose_payment"})
        send(chat_id, f"รวม {subtotal} บาท\nค่าส่ง: {'ฟรี' if shipping == 0 else str(shipping)+' บาท'}\n*รวม {total} บาท*\n\n1️⃣ โอนธนาคาร\n2️⃣ เก็บเงินปลายทาง\n3️⃣ พร้อมเพย์")
    elif state == "choose_payment" and text in ["1","2","3"]:
        payment = {"1":"โอนธนาคาร","2":"เก็บเงินปลายทาง","3":"พร้อมเพย์"}[text]
        if text == "2": orders[chat_id]["total"] += 20
        orders[chat_id]["payment"] = payment
        orders[chat_id]["state"] = "get_name"
        send(chat_id, "กรุณาส่ง *ชื่อ-นามสกุล* ผู้รับครับ")
    elif state == "get_name":
        orders[chat_id]["customer_name"] = text
        orders[chat_id]["state"] = "get_address"
        send(chat_id, "กรุณาส่ง *ที่อยู่จัดส่ง* ครับ")
    elif state == "get_address":
        orders[chat_id]["address"] = text
        orders[chat_id]["state"] = "get_phone"
        send(chat_id, "กรุณาส่ง *เบอร์โทรศัพท์* ครับ")
    elif state == "get_phone":
        o = orders[chat_id]
        send(chat_id, f"✅ *ยืนยันออเดอร์*\n\nชื่อ: {o['customer_name']}\nที่อยู่: {o['address']}\nเบอร์: {text}\nสินค้า: {o['product']['name']} x{o['qty']}\nชำระ: {o['payment']}\nยอดรวม: {o['total']} บาท\n\nขอบคุณครับ! 🙏")
        orders[chat_id] = {"state": "start"}
    else:
        send(chat_id, "พิมพ์ *สนใจ* เพื่อสั่งซื้อได้เลยครับ! 😊")

print("🤖 Bot กำลังทำงาน...")
offset = None
while True:
    try:
        updates = get_updates(offset)
        for u in updates.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message", {})
            if "text" in msg:
                chat_id = msg["chat"]["id"]
                text = msg["text"]
                name = msg["from"].get("first_name", "ลูกค้า")
                handle(chat_id, text, name)
        time.sleep(1)
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(5)
