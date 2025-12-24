# دليل إعداد بوت الأحاديث - Setup Guide

## الخطوات السريعة / Quick Steps

### 1️⃣ تثبيت المكتبات المطلوبة / Install Dependencies

```bash
pip install -r requirements.txt
```

أو يمكنك التثبيت يدوياً:
```bash
pip install python-telegram-bot python-dotenv sqlalchemy
```

### 2️⃣ إنشاء بوت تيليجرام / Create Telegram Bot

1. افتح تطبيق تيليجرام / Open Telegram
2. ابحث عن **@BotFather**
3. أرسل الأمر: `/newbot`
4. اتبع التعليمات:
   - اختر اسماً للبوت (مثال: Hadith Helper)
   - اختر username ينتهي بـ `bot` (مثال: my_hadith_bot)
5. احتفظ بالـ **Token** الذي سيرسله لك

مثال على الـ Token:
```
1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 3️⃣ إعداد الـ Token / Configure Token

#### الطريقة الأولى: ملف .env (موصى بها)

أنشئ ملف باسم `.env` في نفس المجلد:

```bash
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

#### الطريقة الثانية: تعديل الكود مباشرة

افتح ملف `telegram_bot.py` وعدّل:

```python
BOT_TOKEN = "ضع_التوكن_هنا"
```

### 4️⃣ تجهيز قاعدة البيانات / Prepare Database

تأكد من وجود بيانات في قاعدة البيانات:

```bash
python add_books.py
```

### 5️⃣ تشغيل البوت / Run the Bot

للبوت مع دعم .env (موصى به):
```bash
python telegram_bot_env.py
```

أو البوت العادي:
```bash
python telegram_bot.py
```

إذا عمل كل شيء بنجاح، سترى:
```
✅ Bot is running! Press Ctrl+C to stop.
```

### 6️⃣ اختبار البوت / Test the Bot

1. افتح تطبيق تيليجرام
2. ابحث عن البوت باستخدام الـ username الذي اخترته
3. أرسل `/start`
4. جرب الأوامر المختلفة!

---

## الأوامر المتاحة / Available Commands

| الأمر | الوصف | مثال |
|------|------|------|
| `/start` | عرض رسالة الترحيب | `/start` |
| `/random` | حديث عشوائي | `/random` |
| `/books` | قائمة الكتب | `/books` |
| `/search` | البحث عن حديث | `/search الصلاة` |
| `/enable_daily` | تفعيل الحديث اليومي | `/enable_daily` |
| `/disable_daily` | إيقاف الحديث اليومي | `/disable_daily` |

---

## استكشاف الأخطاء / Troubleshooting

### ❌ خطأ: "Invalid token"
- تأكد من صحة الـ Token
- تأكد من عدم وجود مسافات قبل أو بعد الـ Token
- تأكد من نسخ الـ Token كاملاً

### ❌ البوت لا يستجيب
- تأكد من تشغيل البوت `python telegram_bot_env.py`
- تأكد من اتصالك بالإنترنت
- تحقق من Logs في Terminal

### ❌ خطأ: "No module named 'telegram'"
```bash
pip install python-telegram-bot
```

### ❌ خطأ في قاعدة البيانات
- تأكد من وجود `hadith.sqlite3`
- شغل `python add_books.py` لإضافة البيانات

### ❌ الحديث اليومي لا يعمل
- تأكد من أن السيرفر يعمل 24/7
- الوقت المحدد هو 9 صباحاً بتوقيت السيرفر

---

## نصائح متقدمة / Advanced Tips

### تشغيل البوت في الخلفية (Linux/Mac)

```bash
nohup python telegram_bot_env.py > bot.log 2>&1 &
```

### تشغيل البوت كخدمة (Systemd)

أنشئ ملف `/etc/systemd/system/hadith-bot.service`:

```ini
[Unit]
Description=Hadith Telegram Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/ahadith_project
ExecStart=/usr/bin/python3 telegram_bot_env.py
Restart=always

[Install]
WantedBy=multi-user.target
```

ثم:
```bash
sudo systemctl enable hadith-bot
sudo systemctl start hadith-bot
```

### استضافة مجانية

يمكنك استضافة البوت على:
- **Heroku** (مجاني محدود)
- **Railway** (مجاني محدود)
- **PythonAnywhere** (مجاني محدود)
- **Replit** (مجاني)

---

## الدعم / Support

إذا واجهت مشاكل:
1. تحقق من الـ Logs في Terminal
2. تأكد من تحديث جميع المكتبات: `pip install --upgrade -r requirements.txt`
3. راجع هذا الدليل

---

## ملاحظات أمنية / Security Notes

- ⚠️ **لا تشارك الـ Token مع أحد!**
- ⚠️ **لا ترفع ملف .env إلى GitHub!**
- ✅ استخدم `.gitignore` لحماية معلوماتك الحساسة

---

بارك الله فيك 🤲

