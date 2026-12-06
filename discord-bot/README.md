# NOXcraft Discord Bot

بوت إعداد وإدارة لسيرفر NOXcraft، يعمل محليًا على جهازك.

## تشغيل أول مرة
1. أنشئ تطبيقًا وبوتًا من Discord Developer Portal، ثم فعّل Server Members Intent.
2. ادعُ البوت إلى سيرفرك بصلاحيات Manage Roles, Manage Channels, View Channels, Send Messages, Embed Links, Read Message History, Manage Messages, Ban Members, Unban Members (لاستئناف المحظورين), Create Private Threads (اختياري). استخدم OAuth2 URL Generator مع `bot` و`applications.commands`.
3. انسخ `.env.example` إلى `.env`، وضع `DISCORD_TOKEN` و`GUILD_ID` داخله. لا ترسل التوكن لأي شخص ولا ترفعه إلى GitHub.
4. ثبّت Python 3.11 أو أحدث، ثم من هذا المجلد نفّذ:

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py bot.py
```

5. اكتب `/setup` داخل السيرفر. الأمر ينشئ العناصر الناقصة فقط ولا يحذف قنواتك أو رتبك الحالية.

## ما الذي ينشئه؟
- رتب متوافقة بالأسماء مع رتب NOXcraft Minecraft: Owner, Co-Owner, Manager, Admin, Moderator, Helper, Media, VIP, Player.
- أقسام وقنوات ترحيب وقوانين وإعلانات وشات وشركات وألعاب وفعاليات وصوتيات وتذاكر وإدارة خاصة.
- رسالة قوانين بزر موافقة. الموافقة تُحفظ في SQLite؛ لن تظهر للاعب مرة أخرى إلا إذا غيّرت `RULES_VERSION`.
- `/ban` لحظر عضو مع السبب وإرسال رسالة خاصة بها زر فتح تذكرة استئناف.
- `/event` لنشر إعلان فعالية في قناة الفعاليات.

## ترتيب الرتب والأمان
Discord لا يسمح للبوت أن يتجاوز مالك السيرفر، ولا يمكن للبوت تحريك رتبة البوت المُدارة فوق نفسها. بعد أول `/setup` افتح Server Settings > Roles واسحب رتبة البوت يدويًا فوق الرتب التي أنشأها. اترك Owner لمالك السيرفر فقط، ولا تعيّنها تلقائيًا. لا تمنح Administrator إلا إذا كنت تقبل مخاطر الصلاحية الكاملة؛ الصلاحيات المطلوبة مذكورة في الأعلى.

## ملاحظات
- تشغيل البوت من جهازك يعني أنه يعمل فقط أثناء تشغيل الجهاز والبرنامج واتصاله بالإنترنت.
- ملف القوانين الحالي مسودة قابلة للتعديل؛ قبل النشر طابق نصه مع قوانين Minecraft النهائية حرفيًا.
- لا توجد أي ميزة تضمن اكتشاف كل الغش أو أن كل قرار حظر صحيح. راجع الأدلة وسجل GrimAC في Minecraft قبل العقوبة.
- لا تضع التوكن في `bot.py` أو في رسائل الدردشة أو GitHub. إذا انكشف، اعمل Reset Token فورًا من Developer Portal.
