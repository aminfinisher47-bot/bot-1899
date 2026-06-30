import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

TOKEN = os.getenv("BOT_TOKEN")

# ================= WEB SERVER =================
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

def run_web():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=run_web).start()

# ================= DATA =================
user_state = {}
orders = {}

SUPPORT_IDS = ["Mohamab1223459", "Aminfinisher"]

# ================= MENUS =================
main_menu = ReplyKeyboardMarkup(
    [["🛒 خرید محصول جدید"],
     ["📦 لیست سفارش های من"],
     ["💬 پشتیبانی"],
     ["📢 کانال های ما"]],
    resize_keyboard=True
)

product_menu = ReplyKeyboardMarkup(
    [["890", "990", "110"],
     ["870", "650", "115"],
     ["417"],
     ["🔙 برگشت"]],
    resize_keyboard=True
)

model_menu = ReplyKeyboardMarkup(
    [["مدل 1","مدل 2","مدل 3"],
     ["مدل 4","مدل 5","مدل 6"],
     ["مدل 7"],
     ["🔙 برگشت"]],
    resize_keyboard=True
)

payment_menu = ReplyKeyboardMarkup(
    [["💳 کارت به کارت"], ["🔙 برگشت"]],
    resize_keyboard=True
)

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    await update.message.reply_text("🌿 خوش آمدید", reply_markup=main_menu)

    # notify support
    for s in SUPPORT_IDS:
        await context.bot.send_message(
            chat_id=s,
            text=f"👤 کاربر جدید وارد شد: {user_id}"
        )

# ================= HANDLER =================
async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id

    # BACK
    if text == "🔙 برگشت":
        await update.message.reply_text("🔙 منوی اصلی", reply_markup=main_menu)
        return

    # CHANNELS
    if text == "📢 کانال های ما":
        await update.message.reply_text(
            "📢 کانال تلگرام:\nhttps://t.me/+aIdSX6w9bGcyNzk0\n\n"
            "📢 روبیکا:\n@A_M_A_Studio",
            reply_markup=main_menu
        )
        return

    # SUPPORT
    if text == "💬 پشتیبانی":
        await update.message.reply_text(
            "💬 پشتیبانی:\nMohamab1223459\nAminfinisher",
            reply_markup=main_menu
        )
        return

    # BUY
    if text == "🛒 خرید محصول جدید":
        await update.message.reply_text("📦 انتخاب محصول:", reply_markup=product_menu)
        return

    # PRODUCT SELECT
    if text in ["890","990","110","870","650","115","417"]:
        user_state[user_id] = {"product": text}
        await update.message.reply_text(
            f"🛒 شما در حال خرید محصول کد {text} هستید\n🎯 لطفا مدل را انتخاب کنید:",
            reply_markup=model_menu
        )
        return

    # MODEL SELECT
    if text.startswith("مدل"):
        state = user_state.get(user_id, {})
        product = state.get("product", "نامشخص")

        user_state[user_id]["model"] = text

        orders[user_id] = {
            "product": product,
            "model": text,
            "status": "pending_payment"
        }

        await update.message.reply_text(
            f"💰 سفارش شما:\nکد {product} - {text}\n\n"
            "💳 برای پرداخت کارت به کارت را انتخاب کنید:",
            reply_markup=payment_menu
        )
        return

    # PAYMENT
    if text == "💳 کارت به کارت":
        order = orders.get(user_id, {})
        await update.message.reply_text(
            "💳 شماره کارت:\n6277601423137387\n\n"
            "👤 به نام: زهرا شمشیری\n\n"
            f"🛒 سفارش: {order.get('product')} - {order.get('model')}\n\n"
            "📩 لطفا فیش واریزی را ارسال کنید"
        )
        orders[user_id]["status"] = "waiting_receipt"
        return

    # RECEIPT (photo or text)
    if update.message.photo or update.message.text:
        order = orders.get(user_id)

        if order and order.get("status") == "waiting_receipt":
            orders[user_id]["status"] = "waiting_address"

            # send to support
            for s in SUPPORT_IDS:
                await context.bot.send_message(
                    chat_id=s,
                    text=f"📥 فیش جدید از {user_id}\nمحصول: {order['product']} - {order['model']}"
                )

            await update.message.reply_text(
                "📍 لطفا آدرس کامل + کد پستی خود را ارسال کنید\n"
                "(در صورت امکان لوکیشن هم ارسال کنید)"
            )
            return

        # address stage
        if order and order.get("status") == "waiting_address":
            orders[user_id]["address"] = text
            orders[user_id]["status"] = "done"

            for s in SUPPORT_IDS:
                await context.bot.send_message(
                    chat_id=s,
                    text=f"📦 سفارش کامل شد\nUser: {user_id}\nAddress: {text}"
                )

            await update.message.reply_text("✅ سفارش شما ثبت شد. ممنون 🙏")

# ================= RUN =================
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.ALL, handler))

print("Bot running...")
app.run_polling()