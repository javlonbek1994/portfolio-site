"""
Tarixiy tafakkurni baholash majmuasi va tajriba-sinov natijalari.

  /baholash              - vositalar ro'yxati, mezonlar, darajalar
  /baholash/test         - tarixiy-faktologik test (avtomatik tekshiriladi)
  /baholash/<vosita>     - yozma topshiriqlar
  /baholash/portfolio    - elektron portfolio va rubrika (5-15 ball)
  /natijalar             - tajriba-sinov natijalari

Mazmun dissertatsiyaning 21-35-ilovalariga asoslangan. Talaba javoblari
serverga yuborilmaydi, uning o'z brauzerida saqlanadi (localStorage).
"""
from flask import abort, render_template

MEZONLAR = [
    ("Kognitiv", "Tarixiy voqea-hodisalarni xronologik, sabab-oqibat va kontekstual jihatdan anglash; eksponatning tarixiy mazmunini aniqlash."),
    ("Tahliliy", "Manbaning kelib chiqishi, mazmuni va ahamiyatini aniqlash; turli manbalarni qiyoslash va dalillarni baholash."),
    ("Empatik", "Tarixiy shaxs va voqealarni davr kontekstida anglash; turli tarixiy nuqtayi nazarlarni tushunish."),
    ("Faoliyatli", "Real va virtual ekspozitsiya bilan mustaqil ishlash; muzey materiallari asosida xulosa va argument yaratish."),
    ("Refleksiv", "O‘z fikrini dalillar bilan asoslash; o‘z tarixiy bilish faoliyatini tanqidiy baholash."),
]

BALLAR = [
    (3, "Ko‘rsatkich to‘liq va mustaqil namoyon bo‘ladi"),
    (2, "Ko‘rsatkich qisman yoki o‘qituvchi yordamida namoyon bo‘ladi"),
    (1, "Ko‘rsatkich reproduktiv darajada yoki deyarli namoyon bo‘lmaydi"),
]

DARAJALAR = [
    ("Yuqori", "13–15 ball", "Eksponat va yozma manbani mustaqil tahlil qiladi, ishonchliligi va cheklovlarini asoslaydi. Muqobil talqinlarni qiyoslab, xulosasini dalillar bilan himoya qiladi."),
    ("O‘rta", "9–12 ball", "Manbaning asosiy belgilarini aniqlaydi, lekin ishonchlilik va cheklovlarni to‘liq asoslamaydi. Dalillarga tayanadi, muqobil qarashlarni yetarli tahlil qilmaydi."),
    ("Past", "5–8 ball", "Ma’lumotni asosan yodlangan faktlar darajasida bayon qiladi. Xulosasi bitta manbaga yoki tayyor talqinga tayanadi."),
]

# Yozma vositalar. fields: (kalit, savol, ko'rsatma)
VOSITALAR = {
    "besh-savol": {
        "nom": "“Manbaga besh savol”", "mezon": "Tahliliy", "icon": "🔎",
        "qisqa": "Eksponat yoki hujjatni besh savol asosida tahlil qilish.",
        "vazifa": "Virtual muzeydan yoki real ekspozitsiyadan bitta eksponat yoxud hujjat tanlang va besh savolga javob yozing. Taxmin bilan aniq dalilni ajratib ko‘rsating.",
        "fields": [
            ("manba", "Tanlangan manba", "Nomi, davri, materiali, qaysi muzeyda saqlanishi, inventar raqami (bo‘lsa)"),
            ("kim", "1. Uni kim yaratgan?", "Muallif, usta yoki ijtimoiy guruh"),
            ("nega", "2. Nima uchun yaratilgan?", "Vazifasi va yaratilish sharoiti"),
            ("kimga", "3. Kim uchun yaratilgan?", "Foydalanuvchi yoki o‘quvchi"),
            ("dalil", "4. Nimaga dalil bo‘ladi?", "Manbadan bevosita ko‘rinadigan belgi yoki ma’lumotga tayaning"),
            ("chegara", "5. Nimaga dalil bo‘lolmaydi?", "Manbaning cheklovi va uni qaysi boshqa manba bilan tekshirish kerakligi"),
        ],
    },
    "sabab-oqibat": {
        "nom": "Sabab-oqibat xaritasi", "mezon": "Kognitiv, tahliliy", "icon": "🧭",
        "qisqa": "Tarixiy vaziyatning sabab va oqibatlarini ahamiyatiga ko‘ra tartiblash.",
        "vazifa": "Keys: XX asr boshida Turkistonda yangi usul maktablari ochildi va ularga turli ijtimoiy guruhlar turlicha munosabat bildirdi. Sabab va oqibatlarni muhimligi bo‘yicha tartiblang.",
        "fields": [
            ("asosiy", "Asosiy sabab", "Bitta sabab va uni asosiy deb hisoblashingizga dalil"),
            ("qoshimcha", "Qo‘shimcha sabablar", "Kamida ikkita, muhimligi bo‘yicha tartibda"),
            ("yaqin", "Yaqin oqibatlar", "Voqeadan keyin tez ko‘ringan o‘zgarishlar"),
            ("uzoq", "Uzoq muddatli oqibatlar", "Keyingi davrlarga ta’siri"),
            ("bogliq", "Bog‘lanish izohi", "Asosiy sabab qaysi oqibatga va qanday olib kelganini tushuntiring"),
        ],
    },
    "davr-odami": {
        "nom": "“Davr odami nigohi”", "mezon": "Empatik", "icon": "👁️",
        "qisqa": "Tarixiy shaxs qarorini uning davri sharoitida asoslash.",
        "vazifa": "XIX asr oxiri – XX asr boshida yashagan hunarmand, savdogar yoki maktabdorni tanlang. U farzandini yangi usul maktabiga berish-bermasligini hal qilmoqda. Uning nomidan qaror motivini asoslang. Har bir fikrni manba yoki eksponatdagi aniq dalil bilan bog‘lang.",
        "fields": [
            ("kim", "Tarixiy shaxs", "Kasbi, yashash joyi, davri"),
            ("sharoit", "Uning sharoiti", "Nimani bilgan, nimani bilmagan, qanday cheklovlari bo‘lgan"),
            ("qaror", "Qarori va motivi", "Birinchi shaxs nomidan yozing"),
            ("dalil", "Har bir fikrga dalil", "Eksponat, hujjat yoki matbuot materiali"),
            ("boshqa", "Boshqa nuqtayi nazar", "Shu vaziyatda boshqa guruh vakili qanday fikrlagan bo‘lardi?"),
        ],
    },
    "esse": {
        "nom": "Eksponat bo‘yicha tahliliy esse", "mezon": "Tahliliy, refleksiv", "icon": "✍️",
        "qisqa": "Ikki-uch manbani qiyoslab, tezis va dalilga asoslangan matn yozish.",
        "vazifa": "Savol: jadidlar maorifni isloh qilish orqali jamiyatni qanday o‘zgartirishni ko‘zlagan va bu g‘oyalar qanday qarshiliklarga duch kelgan? Ikki-uch manbani qiyoslab, 300–500 so‘zlik esse yozing.",
        "fields": [
            ("manbalar", "Foydalanilgan manbalar", "2–3 ta: fotosurat, darslik, matbuot, hujjat"),
            ("tezis", "Tezis", "Asosiy fikringiz, 1–2 gap"),
            ("matn", "Esse matni", "Dalillar, manbalar qiyosi, qarshi fikr va unga javob"),
            ("xulosa", "Xulosa", "Xulosa qanchalik ishonchli va nima uni o‘zgartirishi mumkin?"),
        ],
    },
    "kundalik": {
        "nom": "Refleksiv hisobot", "mezon": "Faoliyatli, refleksiv", "icon": "📝",
        "qisqa": "Mashg‘ulotdan keyin o‘z fikrlash jarayonini tahlil qilish.",
        "vazifa": "“Auditoriya–Muzey–Auditoriya” sikli yakunlangach, savollarga samimiy va aniq javob yozing.",
        "fields": [
            ("ozgarish", "Mening dastlabki taxminim qanday o‘zgardi?", "Avval va keyin qanday fikrda edingiz?"),
            ("ishonch", "Qaysi dalil meni eng ko‘p ishontirdi va nima uchun?", ""),
            ("qiyin", "Qayerda qiynaldim yoki xato qildim?", "Uni qanday tuzatdingiz?"),
            ("dars", "Bu tajribadan maktab darsida qanday foydalanaman?", "Muammoli savol, eksponat, topshiriq, baholash mezoni"),
        ],
    },
}

# To'g'ri javob har doim birinchi yoziladi, sahifada variantlar aralashtiriladi.
TEST = [
    ("Yangi usul maktablarida savod o‘rgatish qaysi usulga tayangan?",
     ["Tovush usuliga", "Hijo yodlash usuliga", "Matn ko‘chirish usuliga", "Jamoa bo‘lib takrorlash usuliga"]),
    ("Ismoil Gasprinskiy birinchi yangi usul maktabini qayerda ochgan?",
     ["Bog‘chasaroyda", "Samarqandda", "Orenburgda", "Istanbulda"]),
    ("“Padarkush” dramasining muallifi kim?",
     ["Mahmudxo‘ja Behbudiy", "Abdulla Avloniy", "Munavvarqori Abdurashidxonov", "Hamza Hakimzoda Niyoziy"]),
    ("“Turkiy guliston yoxud axloq” asarini kim yozgan?",
     ["Abdulla Avloniy", "Mahmudxo‘ja Behbudiy", "Abdurauf Fitrat", "Ishoqxon Ibrat"]),
    ("“Oyina” jurnalining noshiri kim edi?",
     ["Mahmudxo‘ja Behbudiy", "Munavvarqori Abdurashidxonov", "Ismoil Gasprinskiy", "Abdulla Avloniy"]),
    ("Namanganlik ma’rifatparvar Ishoqxon Ibrat nima tashkil etgan?",
     ["Bosmaxona", "Rasadxona", "Temir yo‘l bekati", "Tibbiyot instituti"]),
    ("Voqealarning to‘g‘ri ketma-ketligi qaysi?",
     ["Bog‘chasaroy maktabi – “Taraqqiy” gazetasi – Turkiston muxtoriyati",
      "“Taraqqiy” gazetasi – Bog‘chasaroy maktabi – Turkiston muxtoriyati",
      "Turkiston muxtoriyati – Bog‘chasaroy maktabi – “Taraqqiy” gazetasi",
      "Bog‘chasaroy maktabi – Turkiston muxtoriyati – “Taraqqiy” gazetasi"]),
    ("Turkiston muxtoriyati qaysi yili e’lon qilingan?",
     ["1917-yil", "1905-yil", "1911-yil", "1924-yil"]),
    ("Jadid maktabi fotosurati bevosita nimaga dalil bo‘ladi?",
     ["Sinf xonasi jihoziga", "O‘quvchilarning bilim darajasiga", "Ota-onalarning maktabga munosabatiga", "Barcha maktablarning umumiy holatiga"]),
    ("1913-yilgi gazeta maqolasini tahlil qilishda birinchi savol qaysi?",
     ["Uni kim va kimga yozgan?", "Uni bugun nashr etsa bo‘ladimi?", "Uning qog‘ozi qancha turadi?", "Unda nechta gap ishlatilgan?"]),
    ("Ikki manba bir voqeani turlicha yoritsa, tadqiqotchi nima qiladi?",
     ["Ikkisini uchinchi manba bilan qiyoslaydi", "Hajmi kattaroq manbani to‘g‘ri deb oladi", "Eskiroq manbani tekshirmay qabul qiladi", "Ikkala manbani ham tahlildan chiqaradi"]),
    ("Tarixiy empatiya nimani anglatadi?",
     ["Qarorni o‘z davri sharoitida tushunish", "O‘tmish shaxslarining ishini oqlash", "Voqeani bugungi qadriyatlar bilan baholash", "Tarixiy shaxsga shaxsiy hurmat bildirish"]),
]

OTM = [  # nom, guruh, soni, yuqori a/s, o'rta a/s, past a/s, o'zlashtirish a/s
    ("Namangan DPI", "Tajriba", 61, 8, 20, 36, 34, 17, 7, "61,7", "73,8"),
    ("Namangan DPI", "Nazorat", 59, 7, 10, 35, 34, 17, 15, "61,0", "63,8"),
    ("Andijon DPI", "Tajriba", 164, 20, 56, 98, 88, 46, 20, "61,4", "74,0"),
    ("Andijon DPI", "Nazorat", 106, 15, 22, 62, 60, 29, 24, "62,3", "66,0"),
    ("Urganch DPI", "Tajriba", 73, 10, 25, 41, 38, 22, 10, "61,2", "73,5"),
    ("Urganch DPI", "Nazorat", 47, 6, 8, 26, 27, 15, 12, "60,3", "63,8"),
    ("Jami", "Tajriba", 298, 38, 101, 175, 160, 85, 37, "61,4", "73,8"),
    ("Jami", "Nazorat", 212, 28, 40, 123, 121, 61, 51, "61,5", "64,9"),
]

MEZON_NATIJA = [  # mezon, TG a/s, NG a/s, farq, t, chi2
    ("Kognitiv", "61,7", "74,3", "61,6", "65,4", "8,9", "4,52", "19,86"),
    ("Tahliliy", "61,4", "73,8", "61,3", "64,8", "9,0", "4,67", "21,09"),
    ("Empatik", "60,7", "73,0", "60,8", "64,3", "8,7", "4,46", "19,20"),
    ("Faoliyatli", "61,7", "74,2", "61,8", "64,9", "9,2", "4,72", "21,76"),
    ("Refleksiv", "61,4", "73,8", "61,8", "65,3", "8,6", "4,42", "18,94"),
]

TAQSIMOT = [  # nom, yuqori, o'rta, past (foiz), sonlar
    ("Tajriba guruhi, avval", 12.8, 58.7, 28.5, (38, 175, 85)),
    ("Tajriba guruhi, so‘ng", 33.9, 53.7, 12.4, (101, 160, 37)),
    ("Nazorat guruhi, avval", 13.2, 58.0, 28.8, (28, 123, 61)),
    ("Nazorat guruhi, so‘ng", 18.9, 57.1, 24.1, (40, 121, 51)),
]


def register_baholash(app):
    @app.route("/baholash")
    def baholash():
        return render_template("baholash.html", vositalar=VOSITALAR, mezonlar=MEZONLAR,
                               ballar=BALLAR, darajalar=DARAJALAR, test_soni=len(TEST))

    @app.route("/baholash/test")
    def baholash_test():
        savollar = [{"q": q, "options": o} for q, o in TEST]
        return render_template("baholash_test.html", savollar=savollar)

    @app.route("/baholash/portfolio")
    def baholash_portfolio():
        vositalar = [{"slug": s, "nom": v["nom"], "fields": [[k, q] for k, q, _ in v["fields"]]}
                     for s, v in VOSITALAR.items()]
        return render_template("baholash_portfolio.html", vositalar=vositalar,
                               mezonlar=MEZONLAR, ballar=BALLAR, test_soni=len(TEST))

    @app.route("/baholash/<slug>")
    def baholash_vosita(slug):
        v = VOSITALAR.get(slug)
        if v is None:
            abort(404)
        return render_template("baholash_vosita.html", slug=slug, v=v)

    @app.route("/natijalar")
    def natijalar():
        return render_template("natijalar.html", otm=OTM, mezon=MEZON_NATIJA, taqsimot=TAQSIMOT)
