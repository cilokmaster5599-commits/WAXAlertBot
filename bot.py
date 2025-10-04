import os
import asyncio
import datetime
import requests
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

user_alerts = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_message = (
        "👋 *Welcome to Wax Alert Bot!*\n\n"
        "Stay ahead of the WAX market with your personal assistant.\n\n"
        "Here's what I can do for you:\n\n"
        "🔔 Get *real-time WAX price updates* and instant alerts\n"
        "📈 Set and manage your *custom price notifications*\n\n"
        "Type /help to explore all commands 🚀"
    )

    keyboard = [
        [InlineKeyboardButton("📊 Check WAX Price", callback_data="price")],
        [InlineKeyboardButton("🔔 Set Alert", callback_data="alert")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        welcome_message, parse_mode="Markdown", reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "📘 *Wax Alert Bot Commands:*\n\n"
        "/start – Start the bot and see welcome info\n"
        "/help – Show all available commands\n"
        "/price – Get the latest WAX price with 7-day chart\n"
        "/alert <price> – Set a price alert (e.g., /alert 0.05)\n"
        "/alerts – View your active alerts\n"
        "/remove <price> – Remove an alert (e.g., /remove 0.05)\n\n"
        "⚠️ If you experience delays or missing data, "
        "it might be due to server downtime or network issues 🙏"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def price_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get(
            "https://api.coingecko.com/api/v3/coins/wax/market_chart",
            params={"vs_currency": "usd", "days": "7"}
        )
        data = response.json()
        prices = data.get("prices", [])
        
        if not prices:
            await update.message.reply_text("❌ No price data available.")
            return
        
        current_price = prices[-1][1]
        await update.message.reply_text(f"💹 *Current WAX Price:* ${current_price:.4f}", parse_mode="Markdown")
        
        times = [datetime.datetime.fromtimestamp(p[0]/1000) for p in prices]
        values = [p[1] for p in prices]
        
        plt.figure(figsize=(10, 5))
        plt.plot(times, values, label="WAX Price (USD)", color="blue", linewidth=2)
        plt.title("WAX Price - Last 7 Days", fontsize=16)
        plt.xlabel("Date", fontsize=12)
        plt.ylabel("Price (USD)", fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        chart_path = "wax_chart.png"
        plt.savefig(chart_path, dpi=100)
        plt.close()
        
        with open(chart_path, "rb") as chart:
            await update.message.reply_photo(chart)
        
        os.remove(chart_path)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Failed to fetch WAX price: {str(e)}")

async def set_alert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not context.args:
        await update.message.reply_text(
            "❌ Please specify a price. Example: /alert 0.05"
        )
        return
    
    try:
        alert_price = float(context.args[0])
        
        if user_id not in user_alerts:
            user_alerts[user_id] = []
        
        if alert_price in user_alerts[user_id]:
            await update.message.reply_text(f"⚠️ You already have an alert set for ${alert_price:.4f}")
            return
        
        user_alerts[user_id].append(alert_price)
        await update.message.reply_text(
            f"✅ Alert set! You'll be notified when WAX reaches ${alert_price:.4f}"
        )
        
    except ValueError:
        await update.message.reply_text("❌ Invalid price format. Please enter a number.")

async def view_alerts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if user_id not in user_alerts or not user_alerts[user_id]:
        await update.message.reply_text("📭 You have no active alerts.")
        return
    
    alerts_list = "\n".join([f"• ${price:.4f}" for price in sorted(user_alerts[user_id])])
    await update.message.reply_text(
        f"🔔 *Your Active Alerts:*\n\n{alerts_list}",
        parse_mode="Markdown"
    )

async def remove_alert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not context.args:
        await update.message.reply_text(
            "❌ Please specify a price. Example: /remove 0.05"
        )
        return
    
    try:
        alert_price = float(context.args[0])
        
        if user_id in user_alerts and alert_price in user_alerts[user_id]:
            user_alerts[user_id].remove(alert_price)
            await update.message.reply_text(f"✅ Alert for ${alert_price:.4f} removed!")
        else:
            await update.message.reply_text(f"❌ No alert found for ${alert_price:.4f}")
            
    except ValueError:
        await update.message.reply_text("❌ Invalid price format. Please enter a number.")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "price":
        await query.edit_message_text("💹 Use /price to get the latest WAX price with chart.")
    elif query.data == "alert":
        await query.edit_message_text("🔔 Use /alert <price> to set a price alert.\nExample: /alert 0.05")

async def check_alerts(app):
    while True:
        try:
            response = requests.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={"ids": "wax", "vs_currencies": "usd"}
            )
            current_price = response.json().get("wax", {}).get("usd")
            
            if current_price:
                for user_id, alerts in list(user_alerts.items()):
                    for alert_price in list(alerts):
                        if current_price >= alert_price:
                            try:
                                await app.bot.send_message(
                                    chat_id=user_id,
                                    text=f"🚨 *PRICE ALERT!*\n\nWAX has reached ${current_price:.4f}\n(Your alert: ${alert_price:.4f})",
                                    parse_mode="Markdown"
                                )
                                user_alerts[user_id].remove(alert_price)
                            except Exception as e:
                                print(f"Failed to send alert to user {user_id}: {e}")
        
        except Exception as e:
            print(f"Error checking alerts: {e}")
        
        await asyncio.sleep(60)

async def post_init(application):
    asyncio.create_task(check_alerts(application))

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).post_init(post_init).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("price", price_command))
    app.add_handler(CommandHandler("alert", set_alert))
    app.add_handler(CommandHandler("alerts", view_alerts))
    app.add_handler(CommandHandler("remove", remove_alert))
    app.add_handler(CallbackQueryHandler(button_callback))

    print("✅ Wax Alert Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
