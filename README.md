# Hadith Telegram Bot 📖

بوت تيليجرام للبحث في الأحاديث النبوية الشريفة

## Features / المميزات

- 🔍 البحث في الأحاديث
- 🎲 حديث عشوائي
- 📚 عرض الكتب المتاحة
- 🌅 حديث يومي تلقائي
- 🇸🇦 واجهة عربية كاملة

## Setup / الإعداد

### 1. Install Dependencies / تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

### 2. Create Telegram Bot / إنشاء البوت

1. افتح تطبيق تيليجرام وابحث عن [@BotFather](https://t.me/BotFather)
2. أرسل الأمر `/newbot`
3. اتبع التعليمات لإنشاء البوت
4. احتفظ بالـ Token الذي سيرسله لك BotFather

### 3. Configure Bot Token / إعداد التوكن

افتح ملف `telegram_bot.py` وعدّل السطر:

```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
```

ضع التوكن الذي حصلت عليه من BotFather

### 4. Make Sure Database is Ready / تأكد من قاعدة البيانات

تأكد من وجود ملف `hadith.sqlite3` يحتوي على الأحاديث. إذا لم يكن موجوداً، قم بتشغيل:

```bash
python add_books.py
```

### 5. Run the Bot / تشغيل البوت

```bash
python telegram_bot.py
```

## Bot Commands / أوامر البوت

- `/start` - عرض رسالة الترحيب
- `/random` - الحصول على حديث عشوائي
- `/books` - عرض قائمة الكتب المتاحة
- `/search <كلمة>` - البحث عن حديث
- `/enable_daily` - تفعيل الحديث اليومي (9 صباحاً)
- `/disable_daily` - إيقاف الحديث اليومي

## Usage Examples / أمثلة الاستخدام

### البحث عن حديث:
```
/search الصلاة
```

### أو أرسل الكلمة مباشرة:
```
الإيمان
```

## Database Structure / هيكل قاعدة البيانات

- **Books** (الكتب): id, name
- **Hadiths** (الأحاديث): id, text, book_id

## Available Books / الكتب المتاحة

- صحيح البخاري (bukhari.json)
- صحيح مسلم (muslim.json)
- موطأ الإمام مالك (mowata2_malik.json)

## Notes / ملاحظات

- يمكن للبوت التعامل مع النصوص العربية بشكل كامل
- البحث يدعم جزء من الكلمة
- الحديث اليومي يُرسل في الساعة 9 صباحاً (بتوقيت السيرفر)
- يمكن لكل مستخدم تفعيل/إيقاف الحديث اليومي بشكل مستقل

## Troubleshooting / حل المشاكل

### Bot doesn't respond / البوت لا يستجيب
- تأكد من صحة الـ Token
- تأكد من اتصالك بالإنترنت
- تأكد من أن البوت قيد التشغيل

### Database errors / أخطاء قاعدة البيانات
- تأكد من وجود ملف `hadith.sqlite3`
- تأكد من أن قاعدة البيانات تحتوي على بيانات

## License / الترخيص

Free to use for Islamic education purposes

