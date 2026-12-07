# qureo-bot

بوت مذاكرة البكالوريا على تليجرام: **@HassanQureobot**

مادتين: البرمجة + الثقافة المالية. شرح مفاهيم، أسئلة تدريب بإجاباتها وشرح، وحفظ التقدم.

## شغال على

- Render (خطة Free): https://qureo-bot-0j3f.onrender.com
- التوكن متسجل في Environment Variables باسم `BOT_TOKEN` — مش مكتوب في الكود.

## مهم

الخطة المجانية على Render بتنام بعد 15 دقيقة من غير زيارات.
فيه ملف `.github/workflows/keepalive.yml` بيزور اللينك كل 5 دقايق تلقائيًا عشان البوت يفضل صاحي 24 ساعة.

## تحديث الكود

عدّل `bot.py` هنا في GitHub، وبعدها من Render: Manual Deploy → Deploy latest commit.
