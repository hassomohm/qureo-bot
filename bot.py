# -*- coding: utf-8 -*-
"""بوت مذاكرة البكالوريا — HassanQureobot
البرمجة + الثقافة المالية
Python 3 only, no external packages.
"""
import os, json, random, threading, urllib.request, urllib.parse, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
API = "https://api.telegram.org/bot%s/" % TOKEN
DATA_FILE = "scores.json"

SUBJECTS = {
    "prog": {
        "name": "البرمجة",
        "topics": {
            "vars": ("المتغيرات وأنواع البيانات",
                     "المتغير اسم بنحفظ فيه قيمة.\n"
                     "• int — أعداد صحيحة: 5\n• float — أعداد عشرية: 3.14\n"
                     "• str — نص: \"أهلاً\"\n• bool — True / False\n\n"
                     "name = \"حسن\"\nage = 25\nprint(name, age)"),
            "cond": ("الشروط",
                     "if age >= 18:\n    print(\"بالغ\")\nelse:\n    print(\"صغير\")\n\n"
                     "• if — لو الشرط صح\n• elif — شرط تاني\n• else — غير كده\n"
                     "المسافة البادئة (indent) إجبارية في بايثون."),
            "loops": ("الحلقات",
                      "for i in range(5):\n    print(i)\n\n"
                      "while x < 10:\n    x = x + 1\n\n"
                      "• for — عدد التكرار معروف\n• while — التكرار متعلق بشرط"),
            "func": ("الدوال",
                     "def add(a, b):\n    return a + b\n\nprint(add(3, 4))  # 7\n\n"
                     "• def تعريف • return ترجيع الناتج • parameters المدخلات"),
            "lists": ("القوائم",
                      "nums = [3, 7, 1]\nnums.append(9)\nnums.sort()\n"
                      "print(nums[0])    # 1\nprint(len(nums))  # 4\n\n"
                      "الترقيم يبدأ من 0."),
        },
        "questions": [
            ("إيه نوع البيانات المناسب لاسم شخص؟", ["int", "str", "bool", "float"], 1, "الاسم نص، فبيتخزن في str."),
            ("x = 7 ثم x = x + 3 — كام قيمة x؟", ["7", "3", "10", "73"], 2, "7 + 3 = 10."),
            ("إيه اللي بيطبع؟ print(10 / 4)", ["2", "2.5", "3", "خطأ"], 1, "/ قسمة عشرية = 2.5."),
            ("إيه اللي بيطبع؟ print(10 // 4)", ["2.5", "2", "3", "0"], 1, "// قسمة صحيحة، بتشيل الكسر."),
            ("إيه اللي بيطبع؟ print(7 % 3)", ["2", "1", "3", "0"], 1, "% باقي القسمة = 1."),
            ("إيه الشرط اللي بيشتغل لما x أكبر من 5؟", ["x < 5", "x >= 5", "x > 5", "x == 5"], 2, "> أكبر من، من غير مساواة."),
            ("إيه ناتج print(5 == 5.0)؟", ["True", "False", "خطأ", "5"], 0, "القيمة واحدة، فالناتج True."),
            ("for i in range(4): print(i) — كام رقم هيتطبع؟", ["3", "4", "5", "0"], 1, "0,1,2,3 = أربع أرقام."),
            ("إيه اللي بيوقف الحلقة؟", ["continue", "break", "pass", "return"], 1, "break بتخرج من الحلقة فورًا."),
            ("إيه الفرق بين = و ==؟", ["مفيش فرق", "= تعيين و == مقارنة", "الاتنين مقارنة", "الاتنين تعيين"], 1, "= تحط قيمة، == تقارن."),
            ("الدالة بترجّع الناتج بأي كلمة؟", ["print", "def", "return", "yield"], 2, "return بترجّع القيمة."),
            ("def f(a): return a*2 — print(f(5))؟", ["5", "10", "25", "خطأ"], 1, "5 × 2 = 10."),
            ("nums = [4, 8, 2] — print(nums[1])؟", ["4", "8", "2", "خطأ"], 1, "الترقيم من 0، فالعنصر 1 هو 8."),
            ("إزاي تضيف عنصر آخر القائمة؟", ["nums.add(5)", "nums.append(5)", "nums.push(5)", "nums + 5"], 1, "append تضيف في الآخر."),
            ("إيه طول [1, 2, 3, 4]؟", ["3", "4", "5", "خطأ"], 1, "len = 4."),
            ("إيه نوع 3.0؟", ["int", "float", "str", "bool"], 1, "أي رقم بفاصلة عشرية = float."),
            ("إيه ناتج print(\"5\" + \"3\")؟", ["8", "53", "خطأ", "5 3"], 1, "جمع نصين بيلزقهم = 53."),
            ("إيه ناتج print(True and False)؟", ["True", "False", "خطأ", "0"], 1, "and محتاجة الاتنين True."),
            ("أنسب حلقة لتكرار عدد معروف من المرات؟", ["while", "for", "if", "def"], 1, "for مع range."),
            ("نسيت الـ indent في بايثون — إيه اللي بيحصل؟", ["بيشتغل عادي", "IndentationError", "بيطبع غلط", "بيقف"], 1, "بايثون بتعتمد على المسافات."),
        ],
    },
    "fin": {
        "name": "الثقافة المالية",
        "topics": {
            "budget": ("الميزانية الشخصية",
                       "الميزانية خطة للدخل والمصروف.\n\n"
                       "1) اكتب الدخل الشهري\n2) اكتب المصروفات الثابتة (إيجار، مواصلات)\n"
                       "3) المصروفات المتغيرة (أكل، ترفيه)\n4) الفرق = الادخار\n\n"
                       "القاعدة: لازم تصرف أقل من اللي بتدخله."),
            "save": ("الادخار",
                     "الادخار هو الفرق بين الدخل والاستهلاك.\n\n"
                     "• ادفع لنفسك الأول — خد نسبة من الدخل قبل ما تصرف\n"
                     "• صندوق طوارئ = 3 لـ 6 شهور من مصروفك\n"
                     "• الادخار بيقلل الاعتماد على القروض"),
            "interest": ("الفائدة البسيطة والمركبة",
                         "البسيطة: الفائدة = المبلغ × المعدل × المدة\n"
                         "1000 × 10% × 3 سنين = 300\n\n"
                         "المركبة: الفائدة بتتحسب على المبلغ + الفوائد السابقة\n"
                         "1000 × (1.10)^3 = 1331\n\n"
                         "المركبة بتكبر أسرع مع الوقت."),
            "credit": ("الائتمان والقروض",
                       "الائتمان = إنك تاخد فلوس دلوقتي وتدفعها بعدين.\n\n"
                       "• القرض ليه فائدة وأقساط\n• كل ما المدة تطول، الفائدة تكبر\n"
                       "• التزامن في السداد بيبني سجل ائتماني كويس\n"
                       "• التأخر في السداد بيجيب غرامات"),
            "invest": ("الاستثمار",
                       "الاستثمار تحويل المدخرات لأصول بتدر عائد.\n\n"
                       "• العائد — المكسب\n• المخاطرة — احتمال الخسارة\n"
                       "• السيولة — سرعة تحويل الأصل لفلوس\n\n"
                       "قاعدة: عائد أعلى = مخاطرة أعلى. متحطش كل فلوسك في حاجة واحدة."),
            "inflation": ("التضخم",
                          "التضخم ارتفاع عام في الأسعار، وبالتالي قيمة الفلوس بتقل.\n\n"
                          "لو معاك 1000 جنيه والتضخم 15%، هتشتري بيهم أقل بنسبة 15% السنة الجاية.\n\n"
                          "عشان كده الادخار في البيت لوحده بيخسر قيمته، والاستثمار بيحافظ عليها."),
        },
        "questions": [
            ("الميزانية الشخصية معناها إيه؟", ["تسجيل الدخل والمصروف", "قرض من البنك", "شراء أسهم", "دفع الضرائب"], 0, "الميزانية خطة للدخل والمصروف."),
            ("لو الدخل 5000 والمصروف 4200، الادخار كام؟", ["200", "800", "5000", "4200"], 1, "5000 − 4200 = 800."),
            ("صندوق الطوارئ المفروض يغطي كام؟", ["شهر", "3 لـ 6 شهور", "سنة كاملة", "أسبوع"], 1, "من 3 لـ 6 شهور من المصروف."),
            ("فائدة بسيطة: 1000 جنيه × 10% × 3 سنين = ؟", ["100", "300", "1331", "30"], 1, "1000 × 0.10 × 3 = 300."),
            ("إيه اللي بيميز الفائدة المركبة؟", ["بتتحسب على الأصل بس", "بتتحسب على الأصل + الفوائد السابقة", "مفيش فايدة", "بتقل مع الوقت"], 1, "عشان كده بتكبر أسرع."),
            ("العائد الأعلى عادةً معناه إيه؟", ["مخاطرة أقل", "مخاطرة أعلى", "مفيش مخاطرة", "سيولة أعلى"], 1, "قاعدة أساسية: عائد أعلى = مخاطرة أعلى."),
            ("السيولة معناها إيه؟", ["سرعة تحويل الأصل لفلوس", "ارتفاع السعر", "قيمة الفائدة", "حجم القرض"], 0, "السيولة = سهولة وسرعة التحويل لكاش."),
            ("التضخم بيعمل إيه في قيمة الفلوس؟", ["بيزودها", "بيقللها", "مبيأثرش", "بيوقفها"], 1, "الأسعار بتزيد فالقوة الشرائية بتقل."),
            ("إيه أحسن وقت تدخر فيه؟", ["آخر الشهر لو فضل حاجة", "أول ما الدخل يدخل", "بعد ما تصرف", "مبتدخرش"], 1, "ادفع لنفسك الأول."),
            ("التأخر في سداد القرض بيعمل إيه؟", ["مفيش حاجة", "غرامات ومشاكل في السجل الائتماني", "بيزود الحد الائتماني", "بيلغي القرض"], 1, "تأخير = غرامات وسجل وحش."),
            ("لو التضخم 15% وإنت مدخر في البيت، إيه اللي بيحصل؟", ["قيمة فلوسك بتقل", "بتزيد", "ثابتة", "مفيش تضخم"], 0, "الفلوس السائلة بتفقد قوتها الشرائية."),
            ("متخصصش كل فلوسك في استثمار واحد ليه؟", ["عشان التنويع بيقلل المخاطرة", "عشان العائد أعلى", "عشان الضرائب", "عشان السيولة"], 0, "التنويع بيوزع المخاطرة."),
        ],
    },
}

scores = {}
prefs = {}
lock = threading.Lock()

def load_scores():
    global scores, prefs
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        scores = data.get("scores", {})
        prefs = data.get("prefs", {})
    except Exception:
        scores, prefs = {}, {}

def save_scores():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"scores": scores, "prefs": prefs}, f)
    except Exception:
        pass

def api(method, payload=None):
    req = urllib.request.Request(
        API + method,
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("api error", method, e, flush=True)
        return None

def menu():
    return {"inline_keyboard": [
        [{"text": "سؤال تدريب", "callback_data": "q"}],
        [{"text": "شرح مفهوم", "callback_data": "t"}],
        [{"text": "تقدمي", "callback_data": "p"}],
        [{"text": "تغيير المادة", "callback_data": "s"}],
    ]}

def subjects_menu():
    rows = [[{"text": SUBJECTS[k]["name"], "callback_data": "s:" + k}] for k in SUBJECTS]
    return {"inline_keyboard": rows}

def send(chat_id, text, markup=None):
    payload = {"chat_id": chat_id, "text": text}
    if markup:
        payload["reply_markup"] = markup
    return api("sendMessage", payload)

def answer_cb(cb_id, text=""):
    api("answerCallbackQuery", {"callback_query_id": cb_id, "text": text})

def q_text(sub, i):
    q, opts, _, _ = SUBJECTS[sub]["questions"][i]
    return "\n".join([q, ""] + ["%s) %s" % ("ABCD"[n], o) for n, o in enumerate(opts)])

def q_markup(sub, i):
    opts = SUBJECTS[sub]["questions"][i][1]
    return {"inline_keyboard": [[{"text": "ABCD"[n], "callback_data": "a:%s:%d:%d" % (sub, i, n)}
                                 for n in range(len(opts))]]}

def topics_menu(sub):
    rows = [[{"text": t[0], "callback_data": "t:%s:%s" % (sub, k)}]
            for k, t in SUBJECTS[sub]["topics"].items()]
    rows.append([{"text": "رجوع", "callback_data": "s"}])
    return {"inline_keyboard": rows}

def progress(uid):
    s = scores.get(uid, {})
    lines = []
    for k, v in SUBJECTS.items():
        d = s.get(k, {"right": 0, "wrong": 0})
        lines.append("%s — صح %d، غلط %d" % (v["name"], d.get("right", 0), d.get("wrong", 0)))
    return "\n".join(lines)

def bump(uid, sub, ok):
    with lock:
        s = scores.setdefault(uid, {})
        d = s.setdefault(sub, {"right": 0, "wrong": 0})
        d["right" if ok else "wrong"] = d.get("right" if ok else "wrong", 0) + 1
        save_scores()

def handle_update(u):
    if "callback_query" in u:
        cb = u["callback_query"]
        cb_id, data = cb["id"], cb.get("data", "")
        chat_id = cb["message"]["chat"]["id"]
        uid = str(cb["from"]["id"])
        parts = data.split(":")

        if data == "q" or data == "t" or data == "p" or data == "s":
            answer_cb(cb_id)
            if data == "s":
                send(chat_id, "اختار المادة:", subjects_menu())
                return
            sub = prefs.get(uid, "prog")
            if sub not in SUBJECTS:
                sub = "prog"
            if data == "q":
                i = random.randrange(len(SUBJECTS[sub]["questions"]))
                send(chat_id, q_text(sub, i), q_markup(sub, i))
            elif data == "t":
                send(chat_id, "اختار مفهوم:", topics_menu(sub))
            else:
                send(chat_id, progress(uid), menu())
            return

        if parts[0] == "s" and len(parts) == 2:
            answer_cb(cb_id)
            sub = parts[1]
            if sub in SUBJECTS:
                with lock:
                    prefs[uid] = sub
                    save_scores()
                send(chat_id, "مادة: " + SUBJECTS[sub]["name"], menu())
            return

        if parts[0] == "t" and len(parts) == 3:
            answer_cb(cb_id)
            sub, k = parts[1], parts[2]
            if sub in SUBJECTS and k in SUBJECTS[sub]["topics"]:
                title, body = SUBJECTS[sub]["topics"][k]
                send(chat_id, title + "\n\n" + body, menu())
            return

        if parts[0] == "a" and len(parts) == 4:
            sub, qi, ci = parts[1], int(parts[2]), int(parts[3])
            if sub not in SUBJECTS:
                return
            qs = SUBJECTS[sub]["questions"]
            if qi >= len(qs):
                return
            correct = qs[qi][2]
            ok = (ci == correct)
            bump(uid, sub, ok)
            answer_cb(cb_id, "صح" if ok else "غلط")
            head = "صح ✅" if ok else "غلط ❌ — الصح: %s) %s" % ("ABCD"[correct], qs[qi][1][correct])
            send(chat_id, head + "\n\n" + qs[qi][3], menu())
        return

    msg = u.get("message") or u.get("edited_message")
    if not msg:
        return
    chat_id = msg["chat"]["id"]
    uid = str(msg["from"]["id"])
    text = (msg.get("text") or "").strip()
    low = text.lower()

    if low.startswith("/start"):
        send(chat_id, "أهلاً 👋\nأنا بوت مذاكرة البكالوريا.\n\n"
                      "• سؤال تدريب — أسألك وأشرح الإجابة\n"
                      "• شرح مفهوم — شرح مبسط\n"
                      "• تقدمي — نتيجتك\n\n"
                      "نبدأ بأنهي مادة؟", subjects_menu())
    elif text in ("سؤال", "سؤال تدريب"):
        i = random.randrange(len(SUBJECTS["prog"]["questions"]))
        send(chat_id, q_text("prog", i), q_markup("prog", i))
    elif text in ("شرح", "شرح مفهوم"):
        send(chat_id, "اختار المادة:", subjects_menu())
    elif text in ("تقدمي", "تقدم"):
        send(chat_id, progress(uid), menu())
    else:
        send(chat_id, "اختار من الأزرار 👇", menu())

class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"ok")
    def log_message(self, *a):
        pass

def start_health():
    port = int(os.environ.get("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), Health).serve_forever()

def poll():
    offset = None
    while True:
        params = {"timeout": 50}
        if offset is not None:
            params["offset"] = offset
        try:
            with urllib.request.urlopen(API + "getUpdates?" + urllib.parse.urlencode(params), timeout=70) as r:
                res = json.loads(r.read().decode("utf-8"))
            for u in res.get("result", []):
                offset = u["update_id"] + 1
                try:
                    handle_update(u)
                except Exception as e:
                    print("handle error", e, flush=True)
        except Exception as e:
            print("poll error", e, flush=True)
            time.sleep(3)

if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("BOT_TOKEN env var is missing")
    load_scores()
    threading.Thread(target=start_health, daemon=True).start()
    print("bot started", flush=True)
    poll()
