"""
بوت تليجرام للإرسال التلقائي للمحتوى اليومي
الإصدار: 1.0
"""

import logging
import random
import asyncio
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    JobQueue,
)
import sys
import os

# إضافة مسار المشروع
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from content.religious_content import (
    MORNING_AZKAR, EVENING_AZKAR, SALAWAT_MESSAGES, ISTIGHFAR_MESSAGES,
    MOTIVATIONAL_MESSAGES, PRODUCTIVITY_MESSAGES, VIBE_CODING_MESSAGES,
    GENERAL_ISLAMIC_CONTENT, PRAYER_REMINDERS, SELF_DEVELOPMENT
)
from utils.content_fetcher import fetch_trends, fetch_ai_news, get_daily_news, get_tech_content, get_entrepreneurial_content

# إعداد التسجيل
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============ إعدادات البوت ============
BOT_TOKEN = "8767595146:AAF4-nOlilt3KljR1HJMIbld573q8dZy91o"

# ============ جدول الرسائل (24 ساعة) ============
SCHEDULE = {
    8: {"type": "news", "title": "🌅 ملخص الأخبار", "content_func": lambda: format_news_message()},
    9: {"type": "ai", "title": "🤖 أخبار الذكاء الاصطناعي", "content_func": lambda: random.choice(fetch_ai_news())},
    10: {"type": "trends", "title": "📊 الترندات الرائجة", "content_func": lambda: random.choice(fetch_trends())},
    11: {"type": "vibe", "title": "💻 Vibe Coding", "content_func": lambda: random.choice(VIBE_CODING_MESSAGES)},
    12: {"type": "azkar", "title": "🕌 الأذكار اليومية", "content_func": lambda: format_azkar_message()},
    13: {"type": "salawat", "title": "💫 الصلاة على النبي ﷺ", "content_func": lambda: random.choice(SALAWAT_MESSAGES)},
    14: {"type": "istighfar", "title": "🤲 الاستغفار", "content_func": lambda: random.choice(ISTIGHFAR_MESSAGES)},
    15: {"type": "tech", "title": "🔧 محتوى تقني", "content_func": lambda: random.choice(get_tech_content())},
    16: {"type": "motivation", "title": "✨ تحفيز وإنجاز", "content_func": lambda: random.choice(MOTIVATIONAL_MESSAGES)},
    17: {"type": "islamic", "title": "🌙 محتوى إسلامي", "content_func": lambda: random.choice(GENERAL_ISLAMIC_CONTENT)},
    18: {"type": "evening", "title": "🌆 الأذكار المسائية", "content_func": lambda: format_evening_message()},
    19: {"type": "productivity", "title": "📈 الإنتاجية", "content_func": lambda: random.choice(PRODUCTIVITY_MESSAGES)},
    20: {"type": "entrepreneur", "title": "🚀 ريادة الأعمال", "content_func": lambda: random.choice(get_entrepreneurial_content())},
    21: {"type": "self_dev", "title": "📚 تطوير الذات", "content_func": lambda: random.choice(SELF_DEVELOPMENT)},
    22: {"type": "prayer", "title": "🕌 تذكير بالصلاة", "content_func": lambda: random.choice(PRAYER_REMINDERS)},
}

# ============ تخزين بيانات المستخدمين ============
# جميع المستخدمين الذين استخدموا /start
all_users = set()  # {chat_id}

# المشتركين في الرسائل المجدولة
user_subscriptions = {}  # {chat_id: {"active": True, "hours": [8,9,...]}}

# قائمة المشرفيين (أضف رقمك هنا)
admin_ids = []  # مثال: [123456789]

# ============ تنسيق الرسائل ============
def format_news_message():
    """تنسيق رسالة الأخبار"""
    news = get_daily_news()
    message = "📰 *ملخص الأخبار اليوم*\n" + "="*20 + "\n\n"

    for category, headlines in news.items():
        if category == "local":
            message += f"{headlines[0]}\n\n"
        elif category == "arab":
            message += f"{headlines[0]}\n\n"
        elif category == "world":
            message += f"{headlines[0]}\n\n"

    message += "="*20 + "\n📅 " + datetime.now().strftime("%Y-%m-%d")
    return message

def format_azkar_message():
    """تنسيق رسالة الأذكار الصباحية"""
    morning = random.choice(MORNING_AZKAR)
    general = random.choice(GENERAL_ISLAMIC_CONTENT)

    return f"🕌 *الأذكار الصباحية*\n\n{morning}\n\n" + "-"*20 + f"\n\n{general}"

def format_evening_message():
    """تنسيق رسالة الأذكار المسائية"""
    evening = random.choice(EVENING_AZKAR)
    general = random.choice(GENERAL_ISLAMIC_CONTENT)

    return f"🌆 *الأذكار المسائية*\n\n{evening}\n\n" + "-"*20 + f"\n\n{general}"

def format_scheduled_message(hour):
    """تنسيق رسالة مجدولة"""
    if hour not in SCHEDULE:
        return None

    schedule_item = SCHEDULE[hour]
    content = schedule_item["content_func"]()

    header = f"{schedule_item['title']}\n" + "─"*20 + "\n\n"

    footer = f"\n\n⏰ {hour}:00 {datetime.now().strftime('%Y-%m-%d')}"
    footer += "\n🔄 جاري التحديث تلقائياً..."

    return header + content + footer

# ============ أوامر البوت ============
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر البداية /start"""
    chat_id = update.effective_chat.id
    user_name = update.effective_chat.first_name or "مستخدم"

    # إضافة المستخدم تلقائياً
    all_users.add(chat_id)

    # تفعيل الاشتراك تلقائياً
    if chat_id not in user_subscriptions:
        user_subscriptions[chat_id] = {"active": True, "hours": list(SCHEDULE.keys())}

    welcome_message = f"""
🤖 *مرحباً {user_name}!*

✅ أنت الآن مشترك تلقائياً في البوت!

يقدم لك هذا البوت محتوى متنوعاً ومتجدداً كل ساعة:

📰 *المحتوى المتاح:*
• ملخص الأخبار المحلية والعربية والعالمية
• آخر أخبار الذكاء الاصطناعي والتقنيات
• الترندات والمواضيع الرائجة
• محتوى Vibe Coding
• الأذكار والأدعية
• محتوى تحفيزي وإنتاجي
• تطوير الذات

🕐 *جدول الرسائل:*
• كل ساعة من 8 صباحاً حتى 10 مساءً
• محتوى ديني في الأوقات المناسبة

📌 *الأوامر المتاحة:*
/start - إعادة تشغيل البوت
/subscribe - تأكيد الاشتراك
/unsubscribe - إلغاء الاشتراك
/schedule - عرض جدول الرسائل
/test - رسالة تجريبية
/stats - إحصائيات البوت

🎯 *لإلغاء الاشتراك:* /unsubscribe
"""

    keyboard = [
        [InlineKeyboardButton("✅ اشتراك", callback_data="subscribe")],
        [InlineKeyboardButton("📅 عرض الجدول", callback_data="schedule")],
        [InlineKeyboardButton("ℹ️ المساعدة", callback_data="help")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(welcome_message, parse_mode="Markdown", reply_markup=reply_markup)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر المساعدة"""
    help_text = """
📖 *دليل الاستخدام*

🕐 *جدول الرسائل:*
• 08:00 - ملخص الأخبار
• 09:00 - أخبار الذكاء الاصطناعي
• 10:00 - الترندات
• 11:00 - Vibe Coding
• 12:00 - الأذكار
• 13:00 - الصلاة على النبي ﷺ
• 14:00 - الاستغفار
• 15:00 - محتوى تقني
• 16:00 - تحفيز
• 17:00 - محتوى إسلامي
• 18:00 - الأذكار المسائية
• 19:00 - الإنتاجية
• 20:00 - ريادة الأعمال
• 21:00 - تطوير الذات
• 22:00 - تذكير بالصلاة

⚙️ *الأوامر:*
/subscribe - اشتراك
/unsubscribe - إلغاء
/schedule - الجدول
/test - رسالة تجريبية
/sendnow - إرسال الآن
"""

    await update.message.reply_text(help_text, parse_mode="Markdown")

async def schedule_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض جدول الرسائل"""
    schedule_text = "📅 *جدول الرسائل المجدولة*\n" + "═"*25 + "\n\n"

    for hour, data in sorted(SCHEDULE.items()):
        schedule_text += f"🕐 *{hour:02d}:00* - {data['title']}\n"

    schedule_text += "\n" + "═"*25
    schedule_text += "\n💡 استخدم /subscribe للاشتراك"

    await update.message.reply_text(schedule_text, parse_mode="Markdown")

async def subscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """الاشتراك في الرسائل"""
    chat_id = update.effective_chat.id

    if chat_id not in user_subscriptions:
        user_subscriptions[chat_id] = {"active": True, "hours": list(SCHEDULE.keys())}

    keyboard = [
        [InlineKeyboardButton("✅ نعم، اشتراك كامل", callback_data="subscribe_all")],
        [InlineKeyboardButton("📋 ساعات محددة", callback_data="subscribe_custom")],
        [InlineKeyboardButton("❌ إلغاء", callback_data="cancel")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🎉 *تم تفعيل الاشتراك!*",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

    logger.info(f"User {chat_id} subscribed successfully")

async def unsubscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إلغاء الاشتراك"""
    chat_id = update.effective_chat.id

    if chat_id in user_subscriptions:
        del user_subscriptions[chat_id]

    await update.message.reply_text(
        "❌ *تم إلغاء الاشتراك*\n\nيمكنك إعادة الاشتراك في أي وقت باستخدام /subscribe"
    , parse_mode="Markdown")

async def test_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إرسال رسالة تجريبية"""
    current_hour = datetime.now().hour
    message = format_scheduled_message(current_hour) or format_scheduled_message(8)

    if message:
        await update.message.reply_text(message, parse_mode="Markdown")
    else:
        await update.message.reply_text("⚠️ حدث خطأ في إرسال الرسالة")

async def send_now_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إرسال رسالة الآن"""
    await update.message.reply_text(
        "📤 *تم استلام طلب الإرسال*\n\nجاري إرسال رسالة تجريبية...",
        parse_mode="Markdown"
    )

    message = format_scheduled_message(8)
    if message:
        await asyncio.sleep(1)
        await update.message.reply_text(message, parse_mode="Markdown")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إحصائيات البوت"""
    stats_message = f"""
📊 *إحصائيات البوت*

👥 *إجمالي المستخدمين:* {len(all_users)}
✅ *المشتركين النشطين:* {len(user_subscriptions)}
📅 *تاريخ الإحصائيات:* {datetime.now().strftime('%Y-%m-%d %H:%M')}

🕐 *جدول الرسائل:*
• 15 رسالة مجدولة يومياً
• من 8 صباحاً حتى 10 مساءً
• محتوى متنوع ومتجدد
"""
    await update.message.reply_text(stats_message, parse_mode="Markdown")

# ============ معالجة الأزرار ============
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة ضغطات الأزرار"""
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat.id

    if query.data == "subscribe":
        user_subscriptions[chat_id] = {"active": True, "hours": list(SCHEDULE.keys())}
        await query.edit_message_text(
            "✅ *تم الاشتراك بنجاح!*\n\nستصلك رسائل تلقائية كل ساعة.\n\nللإلغاء: /unsubscribe",
            parse_mode="Markdown"
        )

    elif query.data == "schedule":
        schedule_text = "📅 *جدول الرسائل*\n" + "═"*20 + "\n\n"
        for hour, data in sorted(SCHEDULE.items()):
            schedule_text += f"🕐 *{hour:02d}:00* - {data['title']}\n"
        await query.edit_message_text(schedule_text, parse_mode="Markdown")

    elif query.data == "help":
        await query.edit_message_text(
            "ℹ️ للمزيد من المساعدة، استخدم /help",
            parse_mode="Markdown"
        )

# ============ جدولة الرسائل (داخل البوت) ============
async def scheduled_task(application: Application):
    """مهمة مجدولة لإرسال الرسائل لجميع المستخدمين"""
    current_hour = datetime.now().hour
    logger.info(f"Checking scheduled message for hour: {current_hour}")

    if current_hour in SCHEDULE:
        message = format_scheduled_message(current_hour)

        if message:
            # عدد الرسائل المرسلة
            sent_count = 0
            failed_count = 0

            # إرسال لجميع المستخدمين
            for chat_id in all_users:
                try:
                    await application.bot.send_message(
                        chat_id=chat_id,
                        text=message,
                        parse_mode="Markdown"
                    )
                    sent_count += 1
                    logger.info(f"Sent scheduled message to {chat_id}")
                except Exception as e:
                    logger.error(f"Failed to send message to {chat_id}: {e}")
                    failed_count += 1

            # إرسال تقرير للمطور/المشرف
            logger.info(f"📊 Sent: {sent_count} | Failed: {failed_count} | Total users: {len(all_users)}")

# ============ تشغيل البوت ============
async def post_init(application: Application):
    """تشغيل بعد تهيئة البوت"""
    logger.info("Bot initialized, starting scheduled tasks...")

    # إعداد job_queue للإرسال المجدول
    job_queue = application.job_queue

    # إضافة مهمة لكل ساعة
    for hour in SCHEDULE.keys():
        # حساب الوقت المتبقي حتى هذه الساعة
        now = datetime.now()
        scheduled_time = now.replace(hour=hour, minute=0, second=0, microsecond=0)

        if scheduled_time <= now:
            scheduled_time += timedelta(days=1)

        interval_seconds = (scheduled_time - now).total_seconds()

        job_queue.run_repeating(
            scheduled_task,
            interval=timedelta(hours=1),
            first=interval_seconds,
            name=f"hourly_{hour}"
        )

    logger.info(f"Scheduled tasks for {len(SCHEDULE)} hours")

def main():
    """الدالة الرئيسية"""
    print("="*50)
    print("🤖 بوت المحتوى اليومي التلقائي")
    print("="*50)

    # بناء التطبيق
    application = Application.builder().token(BOT_TOKEN).post_init(post_init).build()

    # إضافة معالجات الأوامر
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("schedule", schedule_command))
    application.add_handler(CommandHandler("subscribe", subscribe_command))
    application.add_handler(CommandHandler("unsubscribe", unsubscribe_command))
    application.add_handler(CommandHandler("test", test_command))
    application.add_handler(CommandHandler("sendnow", send_now_command))
    application.add_handler(CommandHandler("stats", stats_command))

    # معالج الأزرار
    application.add_handler(MessageHandler(filters.ALL, button_callback))

    # تشغيل البوت
    print("✅ البوت يعمل الآن!")
    print("📱 افتح تليجرام وتفاعل مع البوت")
    print("🛑 اضغط Ctrl+C لإيقاف البوت")
    print("="*50)

    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
