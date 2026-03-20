import logging
import os
from datetime import datetime, time, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# ================== 配置（从环境变量读取）==================
TOKEN = os.getenv("TOKEN")
GROUP_ID = int(os.getenv("GROUP_ID"))   # 必须是负数，如 -1001234567890
CHECK_TIME = time(7, 0)                 # 每天7:00检查
LATE_THRESHOLD = timedelta(minutes=5)

signed_today = set()
status_start = {}      # {user_id: (status, start_time)}

def get_keyboard():
    keyboard = [
        [InlineKeyboardButton("上班打卡", callback_data="sign_in")],
        [
            InlineKeyboardButton("打电话", callback_data="call"),
            InlineKeyboardButton("去洗手间", callback_data="toilet"),
        ],
        [InlineKeyboardButton("离开座位", callback_data="leave_seat")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("打卡机器人启动成功！请使用下方按钮记录状态。", reply_markup=get_keyboard())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    action = query.data
    now = datetime.now()

    if action == "sign_in":
        signed_today.add(user.id)
        await query.edit_message_text(f"{user.full_name} 已准时签到！{now.strftime('%H:%M:%S')}")
    else:
        status_name = {"call": "打电话", "toilet": "去洗手间", "leave_seat": "离开座位"}[action]
        status_start[user.id] = (status_name, now)
        await query.message.reply_text(f"{user.full_name} {status_name} 开始于 {now.strftime('%H:%M:%S')}")

async def daily_check(context: ContextTypes.DEFAULT_TYPE):
    signed_today.clear()
    await context.bot.send_message(GROUP_ID, f"✅ 早上好！现在是 {datetime.now().strftime('%H:%M')}，请点击下方按钮准时签到！", reply_markup=get_keyboard())

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.job_queue.run_daily(daily_check, CHECK_TIME, chat_id=GROUP_ID)
    app.run_polling()

if __name__ == "__main__":
    main()