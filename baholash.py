"""
Tarixiy tafakkurni baholash majmuasi va tajriba-sinov natijalari.

  /baholash              - vositalar ro'yxati, mezonlar, darajalar
  /baholash/test         - tarixiy-faktologik test (avtomatik tekshiriladi)
  /baholash/<vosita>     - yozma topshiriqlar
  /baholash/portfolio    - elektron portfolio va rubrika (5-15 ball)
  /natijalar             - tajriba-sinov natijalari

Mazmun dissertatsiyaning 21-35-ilovalariga asoslangan. Talaba javoblari
uning o'z brauzerida saqlanadi, portfolio sahifasida o'qituvchiga yuboriladi (ishlar.py).
"""
from eksponatlar import tanlangan
from flask import abort, render_template

from baza import YUBORISH
from dissertatsiya import ILOVALAR

MEZONLAR = [
    ("Kognitiv", "Tarixiy voqea-hodisalarni xronologik, sabab-oqibat va kontekstual jihatdan anglash; eksponatning tarixiy mazmunini aniqlash."),
    ("Tahliliy", "Manbaning kelib chiqishi, mazmuni va ahamiyatini aniqlash; turli manbalarni qiyoslash va dalillarni baholash."),
    ("Empatik", "Tarixiy shaxs va voqealarni davr kontekstida anglash; turli tarixiy nuqtayi nazarlarni tushunish."),
    ("Faoliyatli", "Real va virtual ekspozitsiya bilan mustaqil ishlash; muzey materiallari asosida xulosa va argument yaratish."),
    ("Refleksiv", "O‘z fikrini dalillar bilan asoslash; o‘z tarixiy bilish faoliyatini tanqidiy baholash."),
]

# Metodik namuna: talaba ishi emas
NAMUNA = {"besh-savol": {
    "manba": "Hikmatli yozuvli idish, Samarqand, X asr", "havola": "/eksponatlar/hikmatli-idish",
    "savol": "Nimaga dalil bo‘ladi va nimaga dalil bo‘lolmaydi?",
    "javoblar": [
        (3, "Idish X asr Samarqandida sopolga yozuv tushirish hunari bo‘lganiga dalil. Bunday idishlarda malham saqlangani boshqa manbalardan ma’lum, ammo aynan shu idishda nima bo‘lganini u isbotlamaydi. Buni tekshirish uchun ichidagi qoldiq tahlili yoki topilgan joyi haqidagi hisobot kerak.", "Dalil taxmindan ajratilgan, cheklov aytilgan va tekshirish yo‘li ko‘rsatilgan."),
        (2, "Idish Samarqandda sopol buyumlar yasalganini ko‘rsatadi. Unda dori saqlangan. Uning egasi kim bo‘lganini bilmaymiz.", "Dalil bor, cheklov ham bor. Lekin “dori saqlangan” degan fikr aniq fakt qilib yozilgan va manbasi yo‘q."),
        (1, "Idish juda qadimiy va chiroyli. U Samarqand boy shahar bo‘lganini ko‘rsatadi.", "Xulosa idishning o‘zidan kelib chiqmaydi, cheklov aytilmagan."),
    ]}}

# "Muammoli vaziyat" uchun metodik namuna: talaba ishi emas, umumiy vaziyatga yozilgan
MUAMMOLI_NAMUNA = [
    ("Bir muallif yangi usul maktabini olqishlaydi, boshqasi qoralaydi. Demak, ulardan biri yolg‘on gapiryaptimi?",
     "Shart emas. Olqishlagan muallif jadid ziyolisi yoki shunday maktab muallimi bo‘lishi mumkin: u ota-onalarni ishontirmoqchi. Qoralagan muallif eski maktab tarafdori bo‘lishi mumkin: u an’anani va o‘z obro‘sini himoya qiladi. Bu taxmin, chunki mualliflar ko‘rsatilmagan."),
    ("Nega bitta maktab ikki xil baho olgan?",
     "Mualliflar ikki xil mezon bilan qaragan bo‘lishi mumkin. Biri savod tez chiqishini, ikkinchisi diniy tarbiya va odat saqlanishini muhim deb biladi."),
    ("Bir-biriga zid ikki manba bir narsada rozi bo‘lsa, bu fakt ishonchliroqmi?",
     "Ha, ko‘pincha shunday. Ikkalasi ham yangi usul maktabi borligini va u eskisidan farq qilishini tan oladi. Zid tomonlar tasdiqlagani uchun bu fakt ishonchliroq. Lekin ikkalasi bir manbadan ko‘chirmaganini tekshirish kerak."),
    ("Maktabning dars jadvali yoki o‘quvchilar ro‘yxati bu bahsni hal qila oladimi?",
     "Qisman. Ular bahslashish uchun emas, ish yuritish uchun tuzilgan. Nima o‘qitilgani va nechta o‘quvchi bo‘lganini ko‘rsatadi, lekin ta’lim sifatini o‘zicha isbotlamaydi."),
    ("Shu ikki manbaga tayanib, “yangi usul maktabi yaxshi bo‘lgan” deyish mumkinmi?",
     "Yo‘q. Ular maktabning yaxshi yoki yomonligini emas, jamiyatda u haqda bahs bo‘lganini ko‘rsatadi. Ishonch darajasi: bahs borligiga yuqori, ta’lim sifatiga past."),
]

MOSLIK = [
    ("Kognitiv", "Kognitiv"),
    ("Manbaviy-tahliliy", "Tahliliy"),
    ("Empatik-qadriyatli", "Empatik"),
    ("Refleksiv-metodik", "Faoliyatli va refleksiv"),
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


# Dissertatsiyaning 10-, 16- va 24-ilovalaridagi interaktiv faoliyat turlari
RAQAMLI = ("raqamli", "Raqamli tasvir asl eksponatdan nimasi bilan farq qiladi?", "Qaysi ma’lumot (o‘lcham, og‘irlik, material, orqa tomoni) yo‘qolishi mumkin?")
TOPSHIRIQLAR = {
    "korish": {
        "nom": "Ko‘raman – O‘ylayman – So‘rayman", "mezon": "Tahliliy, faoliyatli", "icon": "🖼️",
        "qisqa": "Eksponatni bosqichma-bosqich kuzatish: belgi, taxmin, savol.",
        "vazifa": "Raqamli to‘plamdan yoki muzeydan bitta eksponat tanlang. Avval ko‘ringanini yozing, keyin taxmin qiling, oxirida uni qanday tekshirishni belgilang.",
        "fields": [("eksponat", "Eksponat", "Nomi, davri, muzey"), ("koraman", "Ko‘raman", "Tashqi belgilari, materiali, yozuvi, holati. Taxmin yozmang"), ("oylayman", "O‘ylayman", "Vazifasi, yaratilish sharoiti, kimga tegishli bo‘lgani haqidagi taxmin"), ("sorayman", "So‘rayman", "Taxminni tekshirish uchun qanday qo‘shimcha manba kerak?")],
    },
    "qiyoslash": {
        "nom": "Ikki manbani solishtirish", "mezon": "Kognitiv, tahliliy", "icon": "🔁",
        "qisqa": "Ikki eksponatni davri, vazifasi va dalil qiymati bo‘yicha qiyoslash.",
        "vazifa": "Ikki eksponatni yonma-yon qo‘yib solishtiring. O‘xshashlik va farqni sanab o‘tish yetarli emas: ular nimani isbotlashini ham yozing.",
        "fields": [("eksponat", "Eksponatlar", "Ikkalasining nomi va davri"), ("oxshash", "O‘xshash tomonlari", "Ko‘rinadigan belgilarga tayaning"), ("farq", "Farqli tomonlari", "Davri, materiali, vazifasi, egasi"), ("sabab", "Farqning sababi nimada?", "Davr va jamiyat sharoiti bilan bog‘lang"), ("dalil", "Birgalikda nimani isbotlaydi?", "Bittasi yetarli bo‘lmagan xulosani yozing"), ("chegara", "Nimani isbotlay olmaydi?", "Qaysi uchinchi manba kerak?")],
    },
    "argument": {
        "nom": "Tarixiy argumentatsiya", "mezon": "Tahliliy, refleksiv", "icon": "⚖️",
        "qisqa": "Tezis, dalil, qarshi fikr va xulosadan iborat argument qurish.",
        "vazifa": "Bahsli savol: jadidchilik asosan ma’rifiy harakat bo‘lganmi yoki ijtimoiy-siyosiy harakatmi? Bir pozitsiyani tanlab himoya qiling. Qoida: har bir fikr – bitta dalil.",
        "fields": [("tezis", "Tezis", "Pozitsiyangiz, bitta gap"), ("dalil", "Dalillar", "Kamida ikkita, manbasi bilan"), ("qarshi", "Eng kuchli qarshi fikr", "Boshqa pozitsiya vakili nima der edi?"), ("javob", "Qarshi fikrga javob", ""), ("xulosa", "Xulosa", "Dalillar bu xulosani qay darajada tasdiqlaydi?")],
    },
    "rekonstruksiya": {
        "nom": "Tarixiy rekonstruksiya", "mezon": "Faoliyatli, kognitiv", "icon": "🏗️",
        "qisqa": "Eksponat asosida davr manzarasini qayta tiklash.",
        "vazifa": "Virtual muzeydan bitta eksponat tanlang va u ishlatilgan muhitni qayta tiklang. Dalilga tayangan qismni taxmindan ajrating.",
        "fields": [("eksponat", "Eksponat", "Nomi, davri, muzey"), ("muhit", "U qayerda va qanday ishlatilgan?", ""), ("aniq", "Dalil bilan tasdiqlangan qism", "Har biriga manba ko‘rsating"), ("taxmin", "Taxminiy qism", "Nima uchun shunday deb o‘ylaysiz?"), RAQAMLI],
    },
    "storitelling": {
        "nom": "Storitelling: eksponat hikoyasi", "mezon": "Empatik, faoliyatli", "icon": "📖",
        "qisqa": "Eksponat nomidan dalilli tarixiy hikoya yozish.",
        "vazifa": "Eksponatni hikoyachi qilib, 200–300 so‘zlik hikoya yozing. Hikoyadagi har bir tarixiy tafsilot manbaga tayanishi kerak.",
        "fields": [("eksponat", "Eksponat", "Nomi, davri, muzey"), ("reja", "Hikoya rejasi", "Boshlanishi, burilish nuqtasi, yakuni"), ("matn", "Hikoya matni", ""), ("dalil", "Tafsilotlar manbasi", "Qaysi tafsilot qayerdan olindi, qaysi biri badiiy to‘qima?"), RAQAMLI],
    },
    "kvest": {
        "nom": "Muzey-kvest", "mezon": "Faoliyatli, kognitiv", "icon": "🗺️",
        "qisqa": "Virtual muzey zallari bo‘ylab to‘rt bekatli izlanish.",
        "vazifa": "Virtual muzeyni oching va bekatlarni ketma-ket bajaring. Har bekatda eksponat nomini va uni nega tanlaganingizni yozing. Keyingi bekatga oldingisini asoslagandan keyin o‘ting.",
        "fields": [("b1", "1-bekat. Eng qadimgi eksponatni toping", "Davrini qaysi belgidan bildingiz?"), ("b2", "2-bekat. Hunarmandchilikka oid buyumni toping", "Kim va nima uchun ishlatgan?"), ("b3", "3-bekat. Yozuvi bor manbani toping", "Yozuv nimani bildiradi, nimani bildirmaydi?"), ("b4", "4-bekat. Ta’lim yoki ma’rifatga oid manbani toping", "Oldingi bekatlar bilan qanday bog‘lanadi?"), ("zanjir", "Yakun: to‘rt eksponatni xronologik zanjirga tering", "Zanjir qanday o‘zgarishni ko‘rsatadi?")],
    },
    "muammoli": {
        "nom": "Muammoli vaziyat", "mezon": "Tahliliy, empatik", "icon": "❓",
        "qisqa": "Bir-biriga zid ikki manbani sharhlash.",
        "vazifa": "Vaziyat: bir manba yangi usul maktabini olqishlaydi, boshqasi uni qoralaydi. Ikkalasi ham bir davrda yozilgan. Siz tadqiqotchisiz.",
        "fields": [("kim", "Mualliflar kim bo‘lishi mumkin?", "Ularning manfaati va auditoriyasi"), ("zid", "Zidlikning sababi", ""), ("umumiy", "Ikkala manba qaysi faktda bir xil?", ""), ("uchinchi", "Qaysi uchinchi manba yordam beradi?", "Nega aynan shu manba?"), ("yechim", "Sizning xulosangiz", "Ishonch darajasini ham yozing")],
    },
    "mikro-ssenariy": {
        "nom": "Mikrodars ssenariysi", "mezon": "Refleksiv, faoliyatli", "icon": "🎓",
        "qisqa": "Muzey materiali asosida maktab darsini loyihalash.",
        "vazifa": "O‘rgangan mavzuingiz bo‘yicha muzey bilan bog‘langan 15 daqiqalik mikrodars tuzing.",
        "fields": [("mavzu", "Mavzu va sinf", ""), ("savol", "Muammoli savol", ""), ("eksponat", "Ishlatiladigan eksponatlar", ""), ("varaq", "O‘quvchilar uchun topshiriq varag‘i", "“Ko‘raman – O‘ylayman – So‘rayman” tuzilmasidan foydalaning"), ("mezon", "Baholash mezonlari", "Yuqori, o‘rta va quyi daraja uchun")],
    },
}
BARCHA = {**VOSITALAR, **TOPSHIRIQLAR}

SIKL = [
    ("1. Auditoriya: tayyorlov", "Muammoli savolni tushunish, “manbaga besh savol” sxemasini sinash, gipoteza tuzish", "Muammoli vaziyat yaratish, topshiriq varag‘i va rubrika bilan tanishtirish", "Kognitiv, tahliliy"),
    ("2. Muzey: tadqiqot", "Eksponatni kuzatish, boshqa manbalar bilan qiyoslash, dalillar jadvalini to‘ldirish, kvest", "Savollar bilan yo‘naltirish, tayyor xulosa bermaslik, kuzatuv kartasini to‘ldirish", "Tahliliy, empatik, faoliyatli"),
    ("3. Auditoriya: umumlashtirish", "Dalilni argumentga aylantirish, debat, esse yoki loyiha, refleksiv kundalik, mikro-ssenariy", "Muhokamani boshqarish, rubrika bo‘yicha fikr bildirish, portfolioni tahlil qilish", "Faoliyatli, refleksiv"),
]
SSENARIY = [
    ("Mavzu", "XX asr boshlarida maorif islohoti va jadidchilik: ta’lim orqali jamiyatni o‘zgartirish g‘oyasi"),
    ("Ta’lim maqsadi", "Jadidchilik va maorif islohotlariga oid manbalarni tahlil qilish hamda dalillangan xulosa chiqarish"),
    ("Asosiy muammo", "Jadidlar maorifni isloh qilish orqali jamiyatni qanday o‘zgartirishni ko‘zlagan?"),
    ("Muzey resurslari", "Fotosuratlar, darslik va alifbolar, gazeta-jurnallar, shaxsiy hujjatlar, ma’muriy materiallar"),
    ("Ta’lim shakli", "Auditoriya mashg‘uloti, muzey tadqiqoti, yakuniy seminar"),
    ("Metodlar", "Manba tahlili, qiyosiy tahlil, muammoli savol, munozara, loyiha"),
    ("Yakuniy mahsulot", "Dalillangan tarixiy xulosa va mikrodars ssenariysi"),
]
MANBA_TOPSHIRIQ = [
    ("Jadid maktabi fotosurati", "Fotosurat ta’lim jarayonining qaysi jihatlarini aks ettiradi?", "Vizual tahlil varaqasi"),
    ("Jadid darsligi yoki alifbo", "O‘quv mazmunida qanday yangiliklar ko‘rinadi?", "Darslik tahlili"),
    ("Gazeta yoki jurnal", "Matbuot maorif islohoti g‘oyalarini qanday yoritgan?", "Matbuot manbasi tahlili"),
    ("Ma’muriy hujjat yoki tanqidiy maqola", "Islohotlarga nisbatan qanday munosabat ifodalangan?", "Qiyosiy tahlil yozuvi"),
]
ALGORITM = ["Virtual ekspozitsiya va raqamli manbalar bilan tanishish", "Manbaning kelib chiqishi, davri va kontekstini aniqlash", "Bir nechta manbani qiyoslash, ishonchliligini tekshirish", "Muammoli savol va interaktiv topshiriq asosida talqin qilish", "Natijani umumlashtirish, refleksiya va metodik ishlanma"]

MEZON_SON = [  # 34-ilova: TG yu, o', p (avval, so'ng); NG yu, o', p
    ("Kognitiv", 40, 104, 174, 158, 84, 36, 29, 42, 122, 120, 61, 50),
    ("Tahliliy", 37, 100, 177, 162, 84, 36, 27, 39, 124, 122, 61, 51),
    ("Empatik", 36, 98, 173, 159, 89, 41, 26, 38, 123, 121, 63, 53),
    ("Faoliyatli", 39, 102, 176, 161, 83, 35, 30, 41, 121, 119, 61, 52),
    ("Refleksiv", 38, 101, 175, 160, 85, 37, 28, 40, 125, 123, 59, 49),
    ("Umumiy daraja", 38, 101, 175, 160, 85, 37, 28, 40, 123, 121, 61, 51),
]
ICHKI = [  # 33-ilova
    ("Namangan DPI", "3,15", "9,37", "0,72", "0,67"), ("Andijon DPI", "5,42", "27,83", "1,27", "1,83"),
    ("Urganch DPI", "3,41", "11,04", "0,79", "0,64"), ("Jami", "7,16", "48,11", "1,66", "3,03"),
]
OTM_STAT = [("Namangan DPI", "2,54", "6,21", "0,46"), ("Andijon DPI", "2,92", "8,41", "0,37"), ("Urganch DPI", "2,36", "5,42", "0,44")]

ILOVA_BOLIM = [
    ("Nazariy asos", (1, 2, 3)),
    ("Metodika va texnologiyalar", (4, 5, 8, 10, 16, 17)),
    ("Jadidchilik mavzusidagi ssenariy", (11, 12, 13, 14)),
    ("Baholash va diagnostika", (6, 7, 9, 15, 18)),
    ("Tajriba-sinovning tashkil etilishi", (19, 20, 25)),
]


def register_baholash(app):
    @app.route("/baholash")
    def baholash():
        return render_template("baholash.html", vositalar=VOSITALAR, topshiriqlar=TOPSHIRIQLAR, mezonlar=MEZONLAR, moslik=MOSLIK,
                               ballar=BALLAR, darajalar=DARAJALAR, test_soni=len(TEST))

    @app.route("/baholash/test")
    def baholash_test():
        savollar = [{"q": q, "options": o} for q, o in TEST]
        return render_template("baholash_test.html", savollar=savollar)

    @app.route("/baholash/portfolio")
    def baholash_portfolio():
        vositalar = [{"slug": s, "nom": v["nom"], "fields": [[k, q] for k, q, _ in v["fields"]]}
                     for s, v in BARCHA.items()]
        return render_template("baholash_portfolio.html", vositalar=vositalar,
                               mezonlar=MEZONLAR, ballar=BALLAR, test_soni=len(TEST),
                               yuborish=YUBORISH)

    @app.route("/baholash/<slug>")
    def baholash_vosita(slug):
        v = BARCHA.get(slug)
        if v is None:
            abort(404)
        return render_template("baholash_vosita.html", slug=slug, v=v, eks=tanlangan(), namuna=NAMUNA.get(slug),
                               savollar=MUAMMOLI_NAMUNA if slug == "muammoli" else None)

    @app.route("/natijalar")
    def natijalar():
        return render_template("natijalar.html", otm=OTM, mezon=MEZON_NATIJA, taqsimot=TAQSIMOT,
                               mezon_son=MEZON_SON, ichki=ICHKI, otm_stat=OTM_STAT)

    @app.route("/metodika")
    def metodika():
        return render_template("metodika.html", sikl=SIKL, ssenariy=SSENARIY,
                               manba=MANBA_TOPSHIRIQ, algoritm=ALGORITM)

    @app.route("/ilovalar")
    def ilovalar():
        return render_template("ilovalar.html", bolimlar=ILOVA_BOLIM, ilova=ILOVALAR)

    @app.route("/baholash/kuzatuv")
    def kuzatuv():
        return render_template("kuzatuv.html", mezonlar=MEZONLAR)
