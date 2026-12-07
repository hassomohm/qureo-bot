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
done = {}
lock = threading.Lock()

def load_scores():
    global scores, prefs
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        scores = data.get("scores", {})
        prefs = data.get("prefs", {})
        done = data.get("done", {})
    except Exception:
        scores, prefs, done = {}, {}, {}
    remote = db_load()
    if remote is not None:
        done = remote

def save_scores():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"scores": scores, "prefs": prefs, "done": done}, f)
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

# ===== التخزين الدائم (قاعدة بيانات) =====
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
STORE = "file"


def db_conn():
    import psycopg2
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)


def db_init():
    global STORE
    if not DATABASE_URL:
        print("store: local file (no DATABASE_URL)", flush=True)
        return
    try:
        with db_conn() as c:
            with c.cursor() as cur:
                cur.execute("CREATE TABLE IF NOT EXISTS progress ("
                            "user_id TEXT NOT NULL, item TEXT NOT NULL, "
                            "done_at TIMESTAMPTZ NOT NULL DEFAULT now(), "
                            "PRIMARY KEY (user_id, item))")
            c.commit()
        STORE = "database"
        print("store: database ready", flush=True)
    except Exception as e:
        print("store: init error", type(e).__name__, e, flush=True)


def db_load():
    if not DATABASE_URL:
        return None
    try:
        with db_conn() as c:
            with c.cursor() as cur:
                cur.execute("SELECT user_id, item FROM progress")
                out = {}
                for uid, item in cur.fetchall():
                    out.setdefault(uid, {})[item] = 1
        return out
    except Exception as e:
        print("store: load error", type(e).__name__, e, flush=True)
        return None


def db_set(uid, item, on):
    if not DATABASE_URL:
        return
    try:
        with db_conn() as c:
            with c.cursor() as cur:
                if on:
                    cur.execute("INSERT INTO progress (user_id, item) VALUES (%s, %s) "
                                "ON CONFLICT DO NOTHING", (uid, item))
                else:
                    cur.execute("DELETE FROM progress WHERE user_id = %s AND item = %s",
                                (uid, item))
            c.commit()
    except Exception as e:
        print("store: write error", type(e).__name__, e, flush=True)


# ===== المنهج الحقيقي والتقدم =====
FIN_UNITS = [
    ("1", "أساسيات المال والتمويل", [
        ("u1l1", "دور المال", "كيف نشأ المال | الوظائف الثلاث للمال | أشكال المال الحديث"),
        ("u1l2", "دور التمويل في المجتمع", "الوساطة المالية | المؤسسات المالية وأدوارها | كيف يحرّك التمويل المجتمع"),
        ("u1l3", "البنية الأساسية للاقتصاد", "آليات السوق والأسعار | المؤشرات الاقتصادية | النظم الاقتصادية"),
        ("u1l4", "فهم الزكاة", "ما هي الزكاة | كيف تُحسب | من يستحق"),
    ], None),
    ("2", "أساسيات الأعمال والاقتصاد", [
        ("u2l1", "ما هو المشروع التجاري؟", "أنواع الملكية | الغرض من المشاريع ودورها | المسؤولية الاجتماعية CSR"),
        ("u2l2", "عمليات الأعمال والاقتصاد", "كيف تحرّك الشركات الاقتصاد | سلاسل التوريد والقيمة | المشاريع والحكومة والمجتمع"),
        ("u2l3", "الدخل والنفقات والسلوك الاقتصادي", "أنواع ومصادر الدخل | فهم النفقات | الأسر والاقتصاد"),
    ], ("u2sim", "محاكاة: حياة العمل")),
    ("3", "التمويل الشخصي والائتمان واتخاذ القرار", [
        ("u3l1", "وضع الموازنة وتخصيص الموارد", "ما هي الميزانية | الاحتياجات مقابل الرغبات | تخصيص الموارد"),
        ("u3l2", "الادّخار والتخطيط للمستقبل", "لماذا الادّخار | سحر الفائدة المركبة | التحضير لمخاطر المستقبل"),
        ("u3l3", "العقود والائتمان والمسؤولية المالية", "ما هو العقد | كيف يعمل الائتمان | المسؤولية عن الديون"),
    ], ("u3sim", "محاكاة: رحلة الحياة")),
    ("4", "ريادة الأعمال", [
        ("u4l1", "ما هي ريادة الأعمال؟", "العقلية الريادية | من الفكرة للمشروع | المخاطر والتأثير الاجتماعي"),
        ("u4l2", "نماذج الأعمال وهياكل الإيرادات", "ما هو نموذج العمل | النماذج الشائعة | تصميم تدفّقات الإيراد"),
        ("u4l3", "التكاليف والأرباح وإعادة الاستثمار", "أنواع التكاليف | هوامش الربح | إعادة استثمار الأرباح"),
    ], ("u4sim", "محاكاة: رائد الأعمال")),
    ("5", "أساسيات الاستثمار وإدارة الثروات", [
        ("u5l1", "ما هو الاستثمار؟", "التعريف الأساسي | المخاطرة والعائد | فئات الأصول"),
        ("u5l2", "ما هي الأسهم؟", "أساسيات الأسهم | لماذا تتغيّر الأسعار | كيف يعمل سوق الأسهم"),
        ("u5l3", "التنويع وتقييم الشركات", "مبادئ التنويع | تقييم الشركات | أدوات الاستثمار"),
    ], ("u5sim", "محاكاة: حياة المستثمر")),
    ("6", "الذكاء الاصطناعي والتمويل ومستقبل الأعمال", [
        ("u6l1", "شركات الذكاء الاصطناعي ونماذج الأعمال", "كيف يغيّر AI الأعمال | التكنولوجيا المالية وAI | نماذج أعمال الشركات الناشئة"),
        ("u6l2", "تأثير الذكاء الاصطناعي والثقافة الرقمية", "كيف يغيّر AI الوظائف والمجتمع | الثقافة الرقمية | استراتيجية شخصية"),
    ], None),
]

JS_CHAPTERS = [
    "مقدمة", "الحسابات والنصوص", "المتغيرات", "مراجعة الفهم", "جملة if",
    "جمل if - else", "Else if", "مراجعة", "العامل المنطقي", "العملية التكرارية",
    "مراجعة", "الدالة (1)", "الدالة (2)", "مراجعة", "الأنواع",
    "المصفوفة", "مراجعة", "HTML (1)", "CSS (1)", "مراجعة",
    "الشروط (4)", "التكرار (2)", "الدوال (3)", "مراجعة", "التكرار (3)",
    "المصفوفات (2)", "مراجعة", "for of", "الشروط (5)", "مراجعة",
    "الدوال (4)", "المخطط الانسيابي", "مراجعة", "HTML (2)", "CSS (2)",
    "مراجعة", "جمل switch", "المتبقي (Modulo)", "مراجعة", "const / عدم المساواة",
    "جمل while", "مراجعة", "CSS (3)", "إنشاء موقع ويب", "مراجعة",
    "الدوال / for of / الباقي", "جمل switch (2)", "مراجعة", "جمل while (2)", "Arrays (3)",
    "مراجعة", "عمليات المصفوفات (1)", "عمليات المصفوفات (2)", "مراجعة",
]

PY_CHAPTERS = [
    "مقدمة", "الحسابات والنصوص", "المتغيرات", "مراجعة", "جملة if",
    "جمل if - else", "جمل elif", "مراجعة", "العامل المنطقي", "العملية التكرارية",
    "مراجعة", "الدالة (1)", "الدالة (2)", "مراجعة", "المصفوفة (1)",
    "المصفوفة (2)", "مراجعة", "bool", "الدوال (3)", "مراجعة",
    "مراجعة", "مراجعة", "جملة for والمصفوفة", "مراجعة", "مراجعة",
]

PAGE = 9


def _pct(a, b):
    return 0 if not b else int(round(100.0 * a / b))


def _items_fin():
    out = []
    for num, name, lessons, sim in FIN_UNITS:
        for lid, lname, topics in lessons:
            out.append("fin:" + lid)
        out.append("fin:u%stest" % num)
        if sim:
            out.append("fin:" + sim[0])
    return out


def _items_js():
    return ["js:%d" % i for i in range(len(JS_CHAPTERS))]


def _items_py():
    return ["py:%d" % i for i in range(len(PY_CHAPTERS))]


def _cnt(uid, keys):
    d = done.get(uid, {})
    return sum(1 for k in keys if d.get(k))


def _is_done(uid, key):
    return bool(done.get(uid, {}).get(key))


def _first_unfinished(uid, keys):
    for k in keys:
        if not _is_done(uid, k):
            return k
    return None


def _toggle(uid, key):
    with lock:
        d = done.setdefault(uid, {})
        if d.get(key):
            d.pop(key, None)
            on = False
        else:
            d[key] = 1
            on = True
        save_scores()
    db_set(uid, key, on)
    return on


def progress(uid):
    fi, ji, pi = _items_fin(), _items_js(), _items_py()
    groups = [("الثقافة المالية", fi), ("البرمجة JavaScript", ji), ("البرمجة Python", pi)]
    lines = ["تقدمك في المنهج", ""]
    left = []
    for name, keys in groups:
        n, t = _cnt(uid, keys), len(keys)
        if n >= t:
            lines.append("%s: خلصتها كلها ✅ (%d من %d)" % (name, n, t))
        else:
            lines.append("%s: %d من %d (%d%%)" % (name, n, t, _pct(n, t)))
            left.append(name)
    a = sum(_cnt(uid, k) for _, k in groups)
    tt = sum(len(k) for _, k in groups)
    lines += ["", "الإجمالي: %d من %d (%d%%)" % (a, tt, _pct(a, tt)), ""]
    if not left:
        lines.append("خلصت المنهج كله 🎉 مبروك!")
    elif len(left) == 1:
        lines.append("فاضل لك مادة واحدة: %s" % left[0])
    else:
        lines.append("اللي فاضل: " + " و ".join(left))
    return "\n".join(lines)


def prog_menu():
    return {"inline_keyboard": [
        [{"text": "الثقافة المالية", "callback_data": "cv:fin"}],
        [{"text": "البرمجة — JavaScript", "callback_data": "cv:js"}],
        [{"text": "البرمجة — Python", "callback_data": "cv:py"}],
        [{"text": "رجوع", "callback_data": "m"}],
    ]}


def fin_units_screen(uid):
    fi = _items_fin()
    rows = []
    for num, name, lessons, sim in FIN_UNITS:
        keys = ["fin:" + l[0] for l in lessons] + ["fin:u%stest" % num]
        if sim:
            keys.append("fin:" + sim[0])
        rows.append([{"text": "الوحدة %s · %d/%d · %s" % (num, _cnt(uid, keys), len(keys), name),
                      "callback_data": "cu:fin:%s" % num}])
    rows.append([{"text": "رجوع", "callback_data": "p"}])
    n, t = _cnt(uid, fi), len(fi)
    head = "الثقافة المالية\n%d من %d (%d%%)\n\nاختار الوحدة:" % (n, t, _pct(n, t))
    return head, {"inline_keyboard": rows}


def fin_unit_screen(uid, num):
    unit = None
    for u in FIN_UNITS:
        if u[0] == num:
            unit = u
    if not unit:
        return progress(uid), prog_menu()
    num, name, lessons, sim = unit
    rows, keys, labels, topics_lines = [], [], {}, []
    for lid, lname, topics in lessons:
        key = "fin:" + lid
        keys.append(key)
        labels[key] = lname
        rows.append([{"text": ("✅ " if _is_done(uid, key) else "⬜ ") + lname,
                      "callback_data": "dt:fin:%s:%s" % (lid, num)}])
        topics_lines.append("• %s: %s" % (lname, topics))
    tkey = "fin:u%stest" % num
    keys.append(tkey)
    labels[tkey] = "اختبار الوحدة"
    rows.append([{"text": ("✅ " if _is_done(uid, tkey) else "⬜ ") + "اختبار الوحدة",
                  "callback_data": "dt:fin:u%stest:%s" % (num, num)}])
    if sim:
        skey = "fin:" + sim[0]
        keys.append(skey)
        labels[skey] = sim[1]
        rows.append([{"text": ("✅ " if _is_done(uid, skey) else "⬜ ") + sim[1],
                      "callback_data": "dt:fin:%s:%s" % (sim[0], num)}])
    rows.append([{"text": "رجوع للوحدات", "callback_data": "cv:fin"}])

    nxt = _first_unfinished(uid, keys)
    if nxt:
        where = "▶ التالي: %s" % labels[nxt]
    else:
        nums = [u[0] for u in FIN_UNITS]
        i = nums.index(num)
        if i + 1 < len(FIN_UNITS):
            where = "✅ الوحدة خلصت — التالي: الوحدة %s %s" % (FIN_UNITS[i + 1][0], FIN_UNITS[i + 1][1])
        else:
            where = "✅ الوحدة خلصت، وهي آخر وحدة"
    n, t = _cnt(uid, keys), len(keys)
    head = ("الوحدة %s — %s\n%d من %d (%d%%)\n%s\n\n%s\n\nدوس على أي بند عشان تعلمه خلص أو ترجعه"
            % (num, name, n, t, _pct(n, t), where, "\n".join(topics_lines)))
    return head, {"inline_keyboard": rows}


def chapters_screen(uid, which, page):
    names = JS_CHAPTERS if which == "js" else PY_CHAPTERS
    label = "JavaScript" if which == "js" else "Python"
    keys = ["%s:%d" % (which, i) for i in range(len(names))]
    total = len(keys)
    donen = _cnt(uid, keys)
    pages = max(1, (total + PAGE - 1) // PAGE)
    page = max(0, min(page, pages - 1))
    rows = []
    for i in range(page * PAGE, min(total, page * PAGE + PAGE)):
        rows.append([{"text": ("✅ " if _is_done(uid, keys[i]) else "⬜ ") + "%d. %s" % (i + 1, names[i]),
                      "callback_data": "dt:%s:%d:%d" % (which, i, page)}])
    nav = []
    if page > 0:
        nav.append({"text": "السابق", "callback_data": "cp:%s:%d" % (which, page - 1)})
    if page < pages - 1:
        nav.append({"text": "التالي", "callback_data": "cp:%s:%d" % (which, page + 1)})
    if nav:
        rows.append(nav)
    rows.append([{"text": "رجوع", "callback_data": "p"}])

    nxt = _first_unfinished(uid, keys)
    if nxt is None:
        where = "✅ خلصت كل فصول %s" % label
    else:
        i = keys.index(nxt)
        where = "▶ التالي: %d. %s" % (i + 1, names[i])
    head = ("البرمجة — %s\n%d من %d (%d%%) · صفحة %d من %d\n%s\n\nدوس على الفصل عشان تعلمه خلص أو ترجعه"
            % (label, donen, total, _pct(donen, total), page + 1, pages, where))
    return head, {"inline_keyboard": rows}


def handle_curriculum(chat_id, uid, parts):
    act = parts[0]
    if act == "cv":
        which = parts[1]
        if which == "fin":
            head, kb = fin_units_screen(uid)
        elif which in ("js", "py"):
            head, kb = chapters_screen(uid, which, 0)
        else:
            head, kb = progress(uid), prog_menu()
        send(chat_id, head, kb)
    elif act == "cu":
        head, kb = fin_unit_screen(uid, parts[2])
        send(chat_id, head, kb)
    elif act == "cp":
        head, kb = chapters_screen(uid, parts[1], int(parts[2]))
        send(chat_id, head, kb)
    elif act == "dt":
        which = parts[1]
        if which == "fin":
            _toggle(uid, "fin:" + parts[2])
            head, kb = fin_unit_screen(uid, parts[3])
        else:
            _toggle(uid, "%s:%s" % (which, parts[2]))
            head, kb = chapters_screen(uid, which, int(parts[3]))
        send(chat_id, head, kb)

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

        if parts[0] in ("cv", "cu", "cp", "dt"):
            answer_cb(cb_id)
            handle_curriculum(chat_id, uid, parts)
            return

        if data in ("q", "t", "p", "s", "m"):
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
            elif data == "m":
                send(chat_id, "اختار:", menu())
            else:
                send(chat_id, progress(uid), prog_menu())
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
                      "• تقدمي — المنهج واللي خلصته\n\n"
                      "نبدأ بأنهي مادة؟", subjects_menu())
    elif text in ("سؤال", "سؤال تدريب"):
        i = random.randrange(len(SUBJECTS["prog"]["questions"]))
        send(chat_id, q_text("prog", i), q_markup("prog", i))
    elif text in ("شرح", "شرح مفهوم"):
        send(chat_id, "اختار المادة:", subjects_menu())
    elif text in ("تقدمي", "تقدم"):
        send(chat_id, progress(uid), prog_menu())
    else:
        send(chat_id, "اختار من الأزرار 👇", menu())


def _diag():
    import urllib.request as _u
    res = {}
    ua = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    for name, url in [("sprix", "https://egy.app.spx-learning-square.com/api/v1/auth/me"),
                      ("qureo", "https://me-tp.qureo.education/api/study/students/me")]:
        try:
            rq = _u.Request(url, headers={"User-Agent": ua, "Accept": "application/json"})
            with _u.urlopen(rq, timeout=20) as r:
                res[name] = r.status
        except Exception as e:
            res[name] = "err:%s:%s" % (getattr(e, "code", "?"), type(e).__name__)
    return json.dumps(res)


class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/diag"):
            body = _diag().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"ok")
    def log_message(self, *a):
        pass

def start_health():
    port = int(os.environ.get("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), Health).serve_forever()

def self_ping():
    # Keeps the free Render instance awake so polling never stops.
    url = os.environ.get("RENDER_EXTERNAL_URL") or "https://qureo-bot-0j3f.onrender.com"
    while True:
        time.sleep(600)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                r.read(100)
            print("self-ping ok", flush=True)
        except Exception as e:
            print("self-ping error", e, flush=True)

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
    db_init()
    load_scores()
    threading.Thread(target=start_health, daemon=True).start()
    threading.Thread(target=self_ping, daemon=True).start()
    print("bot started", flush=True)
    poll()
