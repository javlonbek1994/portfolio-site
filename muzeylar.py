"""O‘zbekiston virtual muzeylari katalogi. Sayt tashqi sahifalarga havola beradi, ulardan fayl ko‘chirmaydi."""
from flask import render_template

U = "https://uzbekistan360.uz/ru/location/"


def u(slug):
    return ("360° ko‘rish", U + slug)


def n(sub):
    return ("NazzAR virtual turi", "https://%s360.nazzar.uz/" % sub)


ICCU = "https://iccu.uz/uz"
MARKAZ = [
    ("Barcha bo‘limlar", ICCU + "/exhibition/thematic-galleries"),
    ("Qur’on zali", ICCU + "/exhibition/halls/7"),
    ("Islomdan avvalgi davr", ICCU + "/exhibition/halls/8"),
    ("Buyuk siymolar", ICCU + "/exhibition/halls/1"),
    ("Husayn Boyqaro va Navoiy", ICCU + "/exhibition/halls/10"),
    ("Yangi O‘zbekiston", ICCU + "/exhibition/halls/11"),
    ("Foto va video", ICCU + "/media-library"),
]

# (nom, tavsif, topshiriq, havolalar)
MUZEYLAR = [
    ("Toshkent", [
        ("O‘zbekiston tarixi davlat muzeyi", "Ibtidoiy davrdan hozirgi kungacha bo‘lgan tarix.", "Bitta davr zalini tanlang. Davr qaysi eksponatlar orqali ochilgan, nima ko‘rsatilmagan?", [u("gosudarstvennyi-muzei-istorii-uzbekistana")]),
        ("Temuriylar tarixi davlat muzeyi", "Amir Temur va Temuriylar davri.", "Bitta eksponatni toping: u asl manbami yoki keyin yasalgan tasvirmi?", [u("state-museum-of-timurid-history")]),
        ("Amaliy san’at muzeyi", "Kashtachilik, kulolchilik, zargarlik.", "Bitta so‘zanani saytdagi Shahrisabz so‘zanasi bilan solishtiring.", [u("museum-of-applied-arts-of-uzbekistan")]),
        ("Milliy kiyimlar galereyasi", "O‘zbek milliy liboslari.", "Bitta libos egasi haqida nimani bilish mumkin, nimani bilib bo‘lmaydi?", [u("uzbek-national-dresses-gallery")]),
        ("Ming O‘rik yodgorligi", "Qadimgi Toshkent shahar xarobasi.", "Devor qoldig‘idan shahar hayoti haqida qanday xulosa chiqarish mumkin?", [u("ming-urik-museum")]),
        ("Hazrati Imom majmuasi", "Toshkentning diniy-me’moriy markazi.", "Majmuadagi binolar qaysi davrlarga tegishli? Eski va yangi qismini ajrating.", [u("hazrati-imam-ensemble")]),
        ("Shahidlar xotirasi majmuasi", "Qatag‘on qurbonlari xotirasi.", "Rasmiy hujjat va oila xotirasi bitta voqeani qanday turlicha ko‘rsatadi?", [u("shahidlar-khotirasi-memorial-complex")]),
        ("Adiblar xiyoboni", "Adiblar haykallari.", "Haykal shaxs haqida nimani aytadi va qaysi davrning qarashini bildiradi?", [u("alley-of-writers")]),
        ("Islom Karimov muzeyi", "Mustaqillik davri tarixi.", "Yaqin tarix muzeyida qaysi manbalar yetishmasligi mumkin?", [u("islam-karimov-museum")]),
        ("Qurolli kuchlar davlat muzeyi", "Harbiy tarix va qurol-yarog‘.", "Bitta qurol o‘z davri texnikasi haqida nimani ko‘rsatadi?", [u("state-museum-of-the-armed-forces")]),
        ("Temiryo‘l texnikasi muzeyi", "Parovoz va vagonlar.", "Temiryo‘l Turkiston hayotini qanday o‘zgartirdi? Kim yutdi, kim yutqazdi?", [u("tashkent-museum-of-railway-equipment")]),
        ("Politexnika muzeyi", "Fan va texnika tarixi.", "Bitta ixtironi tanlab, u qaysi ehtiyojdan tug‘ilganini tushuntiring.", [u("tashkent-polytechnic-museum")]),
        ("Tabiat muzeyi", "O‘zbekiston tabiati va jonzotlari.", "Tabiiy sharoit qadimgi manzilgohlar joylashuviga qanday ta’sir qilgan?", [u("the-state-museum-of-nature-of-uzbekistan")]),
        ("Geologiya muzeyi", "Mineral va foydali qazilmalar.", "Qaysi qazilma mintaqa savdosi yoki hunarmandchiligiga ta’sir qilgan?", [u("geological-museum-of-uzbekistan")]),
        ("Yapon asirlari xotirasi muzeyi", "Ikkinchi jahon urushidan keyingi yapon asirlari.", "Shaxsiy buyum va rasmiy hujjat bir taqdirni qanday turlicha ochadi?", [u("museum-of-the-memory-of-japanese-internees")]),
        ("Ikuo Xirayama karvonsaroyi", "Yapon rassomi nomidagi madaniyat markazi.", "Chetdan kelgan rassom nigohi mahalliy nigohdan nimasi bilan farq qiladi?", [u("ikuo-hirayama-international-culture-caravanserai")]),
    ]),
    ("Samarqand", [
        ("Afrosiyob muzeyi", "Qadimgi Samarqand va elchilar tasviri.", "Devoriy rasmdagi elchilar kimligini qaysi belgidan aniqlaysiz?", [u("muzej-istorii-samarkanda-afrasiab3wR"), n("afrasiab"), ("To‘liq dars namunasi", "/misollar/afrosiyob")]),
        ("O‘zbekiston madaniyati tarixi davlat muzeyi", "Arxeologiya, etnografiya va san’at.", "Ikki davrga oid bittadan buyum tanlab, nima o‘zgarganini ayting.", [n("pv")]),
        ("Samarqand viloyat o‘lkashunoslik muzeyi", "Viloyat tarixi va maishiy hayot.", "Boy xonadon buyumi shaharning qolgan aholisi haqida ham gapiradimi?", [n("kr")]),
        ("Mirzo Ulug‘bek rasadxonasi", "XV asr ilm-fani yodgorligi.", "Rasadxona qoldig‘i va “Ziji” jadvali bir-birini qanday to‘ldiradi?", [u("observatoria-ulugbeka-6J2j"), n("observatory"), ("To‘liq dars namunasi", "/misollar/ulugbek")]),
        ("Registon ansambli", "Uch madrasa.", "Uch madrasa qurilgan vaqtni solishtiring. Maydon qanday o‘zgargan?", [u("registan-XN_m"), n("registan")]),
        ("Amir Temur maqbarasi", "Temuriylar dahmasi.", "Me’morchilik hokimiyat haqida qanday xabar beradi?", [n("amirtemur")]),
        ("Bibixonim jome masjidi", "Temur davri yirik inshooti.", "Qaysi qismi asl, qaysi qismi qayta tiklangan? Buni qanday bilasiz?", [u("bibixonimFjI"), n("bibi")]),
        ("Sadriddin Ayniy uy-muzeyi", "Adib va olimning uyi.", "Uy sharoiti Ayniyning esdaliklari bilan mos keladimi?", [n("ayny")]),
    ]),
    ("Buxoro", [
        ("Ark qo‘rg‘oni", "Buxoro hukmdorlari qarorgohi.", "Ark kimni himoya qilgan va kimni ajratib turgan?", [u("krepost-ark-_BvS")]),
        ("Sitorai Mohi Xosa saroyi", "Amirning shahar tashqarisidagi saroyi.", "Bezakda mahalliy va Yevropa uslubini ajrating. Bu nimani bildiradi?", [u("dvorets-sitorai-mokhi-khosa82e")]),
        ("Fayzulla Xo‘jayev uy-muzeyi", "Boy savdogar xonadoni.", "Boy oilada o‘sgan yosh nega islohotchi bo‘lgan? Uy bunga javob beradimi?", [u("fajzulla-khuzhaev-uj-muzeji7DC")]),
    ]),
    ("Xiva va Qoraqalpog‘iston", [
        ("Ichan qal’a", "Ochiq osmon ostidagi muzey-shahar.", "Shahar rejasidan hokimiyat, din va savdo o‘rnini toping.", [u("ichan-qala"), n("khiva")]),
        ("Mennonitlar muzeyi", "Xiva yaqinida yashagan nemis jamoasi.", "Ko‘chib kelganlar mahalliy hayotga nima qo‘shgan? Qaysi dalil bor?", [n("menno")]),
        ("Savitskiy nomidagi san’at muzeyi (Nukus)", "Avangard rassomlik, qoraqalpoq amaliy san’ati.", "Taqiqlangan rasm davr haqida nimani aytadi?", [("Kolleksiyani ko‘rish", "https://savitskymuseum.uz/en/gallery")]),
    ]),
    ("Farg‘ona vodiysi", [
        ("Namangan viloyati tarixi va madaniyati muzeyi", "Namangan vohasi tarixi va etnografiyasi.", "Bitta eksponatning Namangan tarixidagi o‘rnini tahlil qiling.", [u("namangan-viloyat-ulkani-urganish-muzeji8vf?city=13")]),
        ("Farg‘ona viloyat o‘lkashunoslik muzeyi", "Mintaqadagi eski muzeylardan biri.", "XIX asrda ochilgan muzey kim uchun va nima maqsadda yig‘ilgan?", [u("muzejdVQ")]),
        ("Qo‘qon tarixi va madaniyati muzeyi", "Qo‘qon xonligi merosi.", "Xon saroyi muzeyga aylangach, uning ma’nosi qanday o‘zgargan?", [("360° ko‘rish", "https://uzbekistan360.uz/ru?city=12")]),
        ("Uvaysiy uy-muzeyi (Marg‘ilon)", "Shoira Uvaysiy hayoti va ijodi.", "She’r tarixiy manba bo‘la oladimi? Bitta misol keltiring.", [u("uvajsij-uj-muzeji-2XRN")]),
        ("Erkin Vohidov muzeyi (Marg‘ilon)", "Shoir hayoti va ijodi.", "Shaxsiy buyum va asar shoir haqida qanday turli ma’lumot beradi?", [u("erkin-vohidov-muzeji-Fwpx")]),
        ("Bobur uy-muzeyi (Andijon)", "Bobur hayoti va merosi.", "“Boburnoma”dagi Andijon tasvirini muzeydagi tasvir bilan solishtiring.", [u("muzej-boburaS3C"), ("Bobur miniatyurasi", "/eksponatlar/bobur-uchrashuvi")]),
        ("Andijon viloyat o‘lkashunoslik muzeyi", "Viloyat tarixi va tabiati.", "Bitta arxeologik topilma davrini qanday aniqlaysiz?", [u("andizhon-viloyati-ulkashunoslik-muzejiTp0")]),
        ("Andijon adabiyot va san’at muzeyi", "Viloyat adiblari va san’ati.", "Bitta qo‘lyozma yoki kitobga besh savol bering.", [u("andizhon-viloyati-adabijot-va-sanat-muzejiwwD")]),
    ]),
    ("Janubiy va markaziy hududlar", [
        ("Amir Temur nomidagi moddiy madaniyat tarixi muzeyi (Shahrisabz)", "Kesh vohasi tarixi.", "Temur tug‘ilgan yurt uning siyosatida qanday o‘rin tutgan?", [u("muzej-istorii-materialnoj-kultury-imeni-amira-temura-4rdr")]),
        ("Maqom muzeyi (Shahrisabz)", "Maqom san’ati va cholg‘ular.", "Ovozi yozilmagan musiqani tarixchi qanday o‘rganadi?", [u("muzej-makomov-lOr6")]),
        ("Kampirtepa, 3D tiklangan ko‘rinish (Surxondaryo)", "Amudaryo bo‘yidagi qadimgi shahar.", "Tiklangan ko‘rinishning qaysi qismi dalil, qaysi qismi taxmin?", [u("aleksandriya-oksianskaya56K"), ("Fayoztepa namunasi", "/misollar/fayoztepa")]),
        ("Hamid Olimjon va Zulfiya muzeyi (Jizzax)", "Ikki shoir hayoti va ijodi.", "Xat va she’rni solishtiring: qaysi biri davrni aniqroq ko‘rsatadi?", [u("muzej-hamida-alimdzana-i-zulfii-ARJw")]),
        ("Sharof Rashidov muzeyi (Jizzax)", "Sovet davri rahbari va adib.", "Bir shaxsga ikki davrda berilgan bahoni solishtiring.", [("360° ko‘rish", "https://uzbekistan360.uz/ru?city=18")]),
    ]),
]
SONI = 1 + sum(len(m) for _, m in MUZEYLAR)


def register_muzeylar(app):
    app.jinja_env.globals["muzey_soni"] = SONI

    @app.route("/muzeylar")
    def muzeylar():
        return render_template("muzeylar.html", guruh=MUZEYLAR, markaz=MARKAZ, soni=SONI)
