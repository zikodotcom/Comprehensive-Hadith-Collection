import logging
import random
import os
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
from advanced_search import HadithSearcher

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Telegram message limit
TELEGRAM_MAX_LENGTH = 4096


def split_long_message(text, max_length=TELEGRAM_MAX_LENGTH, header="", footer=""):
    """
    Split a long message into multiple parts that fit within Telegram's character limit.
    
    Args:
        text: The text to split
        max_length: Maximum length per message (default: 4096 for Telegram)
        header: Optional header to add to first message
        footer: Optional footer to add to last message
    
    Returns:
        List of message chunks
    """
    if not text:
        return []
    
    # Calculate available space for text in each chunk
    # Reserve space for part indicators like [1/3], [2/3], etc.
    part_indicator_space = 20  # Space for "\n\n[X/Y]"
    available_space = max_length - part_indicator_space
    
    # For first message, subtract header length
    if header:
        first_chunk_space = available_space - len(header)
    else:
        first_chunk_space = available_space
    
    # For last message, subtract footer length
    if footer:
        last_chunk_space = available_space - len(footer)
    else:
        last_chunk_space = available_space
    
    # If text fits in one message
    full_message = (header + text + footer) if header or footer else text
    if len(full_message) <= max_length:
        return [full_message]
    
    # Split into multiple chunks
    chunks = []
    remaining_text = text
    
    # First chunk (with header)
    if header:
        first_chunk_text = remaining_text[:first_chunk_space]
        remaining_text = remaining_text[first_chunk_space:]
        chunks.append(header + first_chunk_text)
    
    # Middle chunks
    while len(remaining_text) > last_chunk_space:
        chunk_text = remaining_text[:available_space]
        remaining_text = remaining_text[available_space:]
        chunks.append(chunk_text)
    
    # Last chunk (with footer)
    if remaining_text:
        if footer:
            chunks.append(remaining_text + footer)
        else:
            chunks.append(remaining_text)
    
    # Add part indicators [1/N], [2/N], etc.
    total_parts = len(chunks)
    if total_parts > 1:
        for i in range(total_parts):
            part_indicator = f"\n\n[{i+1}/{total_parts}]"
            # Make sure adding indicator doesn't exceed limit
            if len(chunks[i]) + len(part_indicator) <= max_length:
                chunks[i] += part_indicator
            else:
                # If it would exceed, trim the chunk slightly
                chunks[i] = chunks[i][:max_length - len(part_indicator)] + part_indicator
    
    return chunks

# Get bot token from environment variable or .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")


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
/enable_daily - تفعيل الحديث اليومي (9 صباحاً)
/disable_daily - إيقاف الحديث اليومي

يمكنك أيضاً إرسال أي كلمة للبحث عن الأحاديث التي تحتويها.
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
            header = f"📖 {hadith.book.name}\n\n"
            message = header + hadith.text
            
            # Split message if too long
            chunks = split_long_message(hadith.text, header=header)
            
            # Send all chunks
            for chunk in chunks:
                await update.message.reply_text(chunk)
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
    """Search for hadiths containing the query using advanced search."""
    if not context.args:
        await update.message.reply_text(
            "الرجاء إدخال كلمة البحث.\n\n"
            "أمثلة:\n"
            "/search الصلاة\n"
            "/search الصلاة الصيام (للبحث عن كلمات متعددة)\n"
            "/search صلاه (البحث الذكي يتجاهل التشكيل)"
        )
        return
    
    query = ' '.join(context.args)
    searcher = HadithSearcher()
    try:
        # Use smart search (handles Arabic normalization)
        hadiths = searcher.smart_search(query, limit=5)
        
        if not hadiths:
            await update.message.reply_text(
                f"لم يتم العثور على أحاديث تحتوي على: {query}\n\n"
                "💡 نصيحة: البحث يتجاهل التشكيل ويبحث عن جذور الكلمات"
            )
            return
        
        await update.message.reply_text(
            f"🔍 تم العثور على نتائج (عرض أول {len(hadiths)}):\n"
        )
        
        for hadith in hadiths:
            # Highlight search terms in the hadith text
            highlighted_text = searcher.highlight_matches(hadith.text, query)
            
            header = f"📖 {hadith.book.name}\n\n"
            footer = f"\n\n{'='*40}"
            
            # Split message if too long
            chunks = split_long_message(highlighted_text, header=header, footer=footer)
            
            # Send all chunks with HTML parse mode
            for chunk in chunks:
                await update.message.reply_text(chunk, parse_mode='HTML')
    
    except Exception as e:
        logger.error(f"Error searching hadith: {e}")
        await update.message.reply_text("عذراً، حدث خطأ في البحث.")
    finally:
        searcher.close()


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle text messages as search queries using advanced search."""
    query = update.message.text
    searcher = HadithSearcher()
    try:
        # Use smart search with Arabic normalization
        hadiths = searcher.smart_search(query, limit=3)
        
        if not hadiths:
            await update.message.reply_text(
                f"لم يتم العثور على أحاديث تحتوي على: {query}\n\n"
                "💡 جرب:\n"
                "• كلمة أخرى\n"
                "• /random للحصول على حديث عشوائي\n"
                "• /search <كلمة> للبحث المتقدم"
            )
            return
        
        await update.message.reply_text(f"🔍 نتائج البحث عن: {query}\n")
        
        for hadith in hadiths:
            # Highlight search terms in the hadith text
            highlighted_text = searcher.highlight_matches(hadith.text, query)
            
            header = f"📖 {hadith.book.name}\n\n"
            footer = f"\n\n{'='*40}"
            
            # Split message if too long
            chunks = split_long_message(highlighted_text, header=header, footer=footer)
            
            # Send all chunks with HTML parse mode
            for chunk in chunks:
                await update.message.reply_text(chunk, parse_mode='HTML')
    
    except Exception as e:
        logger.error(f"Error handling text: {e}")
        await update.message.reply_text("عذراً، حدث خطأ.")
    finally:
        searcher.close()


async def send_daily_hadith(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send daily hadith to all users."""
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
            header = f"🌅 حديث اليوم:\n\n📖 {hadith.book.name}\n\n"
            job = context.job
            
            # Split message if too long
            chunks = split_long_message(hadith.text, header=header)
            
            # Send all chunks
            for chunk in chunks:
                await context.bot.send_message(job.chat_id, text=chunk)
    
    except Exception as e:
        logger.error(f"Error sending daily hadith: {e}")
    finally:
        session.close()


async def enable_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Enable daily hadith for this chat."""
    # Check if job_queue is available
    if context.job_queue is None:
        await update.message.reply_text(
            "عذراً، ميزة الحديث اليومي غير متاحة حالياً.\n"
            "يرجى التواصل مع المطور."
        )
        logger.error("Job queue is not available. Make sure to enable it in the Application builder.")
        return
    
    chat_id = update.effective_message.chat_id
    
    # Remove existing job if any
    current_jobs = context.job_queue.get_jobs_by_name(str(chat_id))
    for job in current_jobs:
        job.schedule_removal()
    
    # Schedule daily hadith at specified time
    context.job_queue.run_daily(
        send_daily_hadith,
        time=time(hour=12, minute=50),
        chat_id=chat_id,
        name=str(chat_id),
    )
    
    await update.message.reply_text(
        "تم تفعيل الحديث اليومي! ✅\n"
        "سيتم إرسال حديث عشوائي يومياً في الساعة 12:47 🕌"
    )


async def disable_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Disable daily hadith for this chat."""
    # Check if job_queue is available
    if context.job_queue is None:
        await update.message.reply_text(
            "عذراً، ميزة الحديث اليومي غير متاحة حالياً."
        )
        return
    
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
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ Error: Please set your BOT_TOKEN!")
        print("1. Get token from @BotFather on Telegram")
        print("2. Create a .env file with: BOT_TOKEN=your_token_here")
        print("3. Or set BOT_TOKEN environment variable")
        return
    
    # Create the Application with job queue enabled
    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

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
    print("✅ Bot is running! Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

