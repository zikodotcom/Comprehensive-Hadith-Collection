import logging
import random
from datetime import time
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from Model import Book, Hadith, Session

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot Token - Replace with your token from BotFather
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    welcome_message = """
السلام عليكم ورحمة الله وبركاته 🌙

مرحباً بك في بوت الأحاديث النبوية الشريفة 📖

الأوامر المتاحة:
/start - عرض هذه الرسالة
/random - الحصول على حديث عشوائي
/books - عرض قائمة الكتب المتاحة
/search <كلمة> - البحث عن حديث

يمكنك أيضاً إرسال أي كلمة للبحث عن الأحاديث التي تحتويها.

سيتم إرسال حديث عشوائي يومياً في الساعة 9 صباحاً 🕌
    """
    await update.message.reply_text(welcome_message)


async def random_hadith(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a random hadith."""
    session = Session()
    try:
        # Get total count of hadiths
        total = session.query(Hadith).count()
        if total == 0:
            await update.message.reply_text("عذراً، لا توجد أحاديث في قاعدة البيانات.")
            return

        # Get random hadith
        random_index = random.randint(0, total - 1)
        hadith = session.query(Hadith).offset(random_index).first()
        
        if hadith:
            message = f"📖 {hadith.book.name}\n\n{hadith.text}"
            await update.message.reply_text(message)
        else:
            await update.message.reply_text("عذراً، حدث خطأ في جلب الحديث.")
    
    except Exception as e:
        logger.error(f"Error getting random hadith: {e}")
        await update.message.reply_text("عذراً، حدث خطأ.")
    finally:
        session.close()


async def list_books(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """List all available books."""
    session = Session()
    try:
        books = session.query(Book).all()
        if not books:
            await update.message.reply_text("لا توجد كتب في قاعدة البيانات.")
            return
        
        message = "📚 الكتب المتاحة:\n\n"
        for book in books:
            hadith_count = len(book.hadiths)
            message += f"• {book.name} ({hadith_count} حديث)\n"
        
        await update.message.reply_text(message)
    
    except Exception as e:
        logger.error(f"Error listing books: {e}")
        await update.message.reply_text("عذراً، حدث خطأ.")
    finally:
        session.close()


async def search_hadith(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Search for hadiths containing the query."""
    if not context.args:
        await update.message.reply_text("الرجاء إدخال كلمة البحث.\nمثال: /search الصلاة")
        return
    
    query = ' '.join(context.args)
    session = Session()
    try:
        # Search in hadith text
        hadiths = session.query(Hadith).filter(
            Hadith.text.like(f'%{query}%')
        ).limit(5).all()
        
        if not hadiths:
            await update.message.reply_text(f"لم يتم العثور على أحاديث تحتوي على: {query}")
            return
        
        await update.message.reply_text(f"تم العثور على {len(hadiths)} نتيجة (عرض أول 5):\n")
        
        for hadith in hadiths:
            message = f"📖 {hadith.book.name}\n\n{hadith.text}\n\n{'='*40}"
            # Split long messages
            if len(message) > 4096:
                message = message[:4093] + "..."
            await update.message.reply_text(message)
    
    except Exception as e:
        logger.error(f"Error searching hadith: {e}")
        await update.message.reply_text("عذراً، حدث خطأ في البحث.")
    finally:
        session.close()


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle text messages as search queries."""
    query = update.message.text
    session = Session()
    try:
        # Search in hadith text
        hadiths = session.query(Hadith).filter(
            Hadith.text.like(f'%{query}%')
        ).limit(3).all()
        
        if not hadiths:
            await update.message.reply_text(
                f"لم يتم العثور على أحاديث تحتوي على: {query}\n\n"
                "جرب كلمة أخرى أو استخدم /random للحصول على حديث عشوائي"
            )
            return
        
        await update.message.reply_text(f"🔍 نتائج البحث عن: {query}\n")
        
        for hadith in hadiths:
            message = f"📖 {hadith.book.name}\n\n{hadith.text}\n\n{'='*40}"
            if len(message) > 4096:
                message = message[:4093] + "..."
            await update.message.reply_text(message)
    
    except Exception as e:
        logger.error(f"Error handling text: {e}")
        await update.message.reply_text("عذراً، حدث خطأ.")
    finally:
        session.close()


async def send_daily_hadith(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send daily hadith to all users (you'll need to track chat_ids)."""
    session = Session()
    try:
        # Get total count of hadiths
        total = session.query(Hadith).count()
        if total == 0:
            return

        # Get random hadith
        random_index = random.randint(0, total - 1)
        hadith = session.query(Hadith).offset(random_index).first()
        
        if hadith:
            message = f"🌅 حديث اليوم:\n\n📖 {hadith.book.name}\n\n{hadith.text}"
            
            # Note: You need to maintain a list of chat_ids to send to
            # For now, this is a placeholder
            # In production, store user chat_ids in a database
            job = context.job
            await context.bot.send_message(job.chat_id, text=message)
    
    except Exception as e:
        logger.error(f"Error sending daily hadith: {e}")
    finally:
        session.close()


async def enable_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Enable daily hadith for this chat."""
    chat_id = update.effective_message.chat_id
    
    # Remove existing job if any
    current_jobs = context.job_queue.get_jobs_by_name(str(chat_id))
    for job in current_jobs:
        job.schedule_removal()
    
    # Schedule daily hadith at 9 AM
    context.job_queue.run_daily(
        send_daily_hadith,
        time=time(hour=9, minute=0),
        chat_id=chat_id,
        name=str(chat_id),
    )
    
    await update.message.reply_text(
        "تم تفعيل الحديث اليومي! ✅\n"
        "سيتم إرسال حديث عشوائي يومياً في الساعة 9 صباحاً 🕌"
    )


async def disable_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Disable daily hadith for this chat."""
    chat_id = update.effective_message.chat_id
    
    current_jobs = context.job_queue.get_jobs_by_name(str(chat_id))
    if not current_jobs:
        await update.message.reply_text("الحديث اليومي غير مفعّل.")
        return
    
    for job in current_jobs:
        job.schedule_removal()
    
    await update.message.reply_text("تم إيقاف الحديث اليومي.")


def main() -> None:
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("random", random_hadith))
    application.add_handler(CommandHandler("books", list_books))
    application.add_handler(CommandHandler("search", search_hadith))
    application.add_handler(CommandHandler("enable_daily", enable_daily))
    application.add_handler(CommandHandler("disable_daily", disable_daily))
    
    # Handle text messages (search)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Run the bot
    logger.info("Starting bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

