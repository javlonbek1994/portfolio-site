"""Namunaviy portfolio: metodik namuna, haqiqiy talaba ishi emas."""
from flask import render_template

from baholash import MUAMMOLI_NAMUNA

ISHLAR = [
    ("Ko‘raman – O‘ylayman – So‘rayman", "Tahliliy, faoliyatli", "hikmatli-idish", [
        ("Ko‘raman", "Bo‘yi past, og‘zi keng, silindrsimon sopol idish. Sirtini qora yozuv aylanib o‘tgan. Siri bir necha joyda ko‘chgan, og‘zining chetida sopol ko‘rinib turibdi."),
        ("O‘ylayman", "Og‘zi keng bo‘lgani uchun ichidagi narsa qo‘l yoki qoshiq bilan olingan bo‘lishi mumkin. Yozuv ko‘zga tashlanadigan joyda, demak u egasi yoki mijoz o‘qishi uchun yozilgan bo‘lsa kerak. Bu taxmin."),
        ("So‘rayman", "Ichida nima saqlangan? Buni qoldiq tahlili ko‘rsatadi. Shu davr dorishunosligiga oid qo‘lyozmada bunday idish tilga olinganmi? Shunga o‘xshash idishlar qayerdan topilgan?")]),
    ("Manbaga besh savol", "Tahliliy", "hikmatli-idish", [
        ("Kim yaratgan?", "Ismi noma’lum kulol. Yozuvni kulolning o‘zi yoki alohida xattot tushirgani ma’lum emas."),
        ("Nima uchun yaratilgan?", "Muzey ma’lumotiga ko‘ra, bunday idishlarda dorishunoslar malham saqlagan."),
        ("Kim uchun yaratilgan?", "Dorishunos yoki uning mijozi uchun bo‘lishi mumkin. Aniq egasi ko‘rsatilmagan."),
        ("Nimaga dalil bo‘ladi?", "X asr Samarqandida sopolga sir berish va yozuv tushirish hunari bo‘lganiga."),
        ("Nimaga dalil bo‘lolmaydi?", "Shaharda nechta dorishunos bo‘lganiga yoki aholining savodxonlik darajasiga. Buning uchun yozma manba kerak.")]),
    ("Ikki manbani solishtirish", "Kognitiv, tahliliy", "shahrisabz-sozanasi", [
        ("Eksponatlar", "Shahrisabz so‘zanasi (1800–1850) va Shahrisabz xalati (XIX asr oxiri)."),
        ("O‘xshash tomonlari", "Ikkalasi Shahrisabzdan, ikkalasi ipak kashta, naqshida o‘simlik shakllari bor."),
        ("Farqning sababi", "So‘zanani ayollar uyda, sep uchun tikkan. Xalat esa kasbiy ustaxona ishiga xos. Demak, bir hunar ham oilada, ham buyurtma asosida yashagan."),
        ("Nimani isbotlay olmaydi?", "Ikki buyum butun Shahrisabz hunarmandchiligini ko‘rsatmaydi. Boshqa buyumlar va hujjatlar kerak.")]),
    ("Muammoli vaziyat", "Tahliliy, empatik", None, MUAMMOLI_NAMUNA),
    ("“Davr odami nigohi”", "Empatik", "bobur-uchrashuvi", [
        ("Tarixiy shaxs", "Akbar saroyidagi rassom, 1590-yillar."),
        ("Uning sharoiti", "Voqeani ko‘rmagan, “Boburnoma” matniga tayangan. Buyurtmachi – Boburning nevarasi, shuning uchun bobosini munosib tasvirlashi kutilgan."),
        ("Qarori va motivi", "Men daryo va otliqlarni matndagidek chizaman, lekin kiyimlarni o‘zim biladigan ko‘rinishda beraman, chunki yuz yil oldingisini ko‘rmaganman."),
        ("Boshqa nuqtayi nazar", "Sulton Ali mirzo tarafdori bo‘lgan rassom bu uchrashuvni boshqacha markazlashtirgan bo‘lardi.")]),
    ("Refleksiv hisobot", "Faoliyatli, refleksiv", None, [
        ("Dastlabki taxminim qanday o‘zgardi?", "Avval idishdagi yozuvni oddiy bezak deb o‘yladim. Tavsifni o‘qigach, u mazmunli matn ekanini bildim."),
        ("Qayerda xato qildim?", "“Idishda dori bo‘lgan” deb aniq fakt sifatida yozgan edim. Keyin “bunday idishlarda saqlangan” deb tuzatdim."),
        ("Darsda qanday foydalanaman?", "7-sinfda idish rasmini tavsifsiz ko‘rsataman. O‘quvchilar avval ko‘rganini yozadi, keyin taxmin qiladi, so‘ng muzey yozuvi bilan solishtiradi.")]),
]
BAHO = [
    ("Kognitiv", 3, "Davr va joy to‘g‘ri ko‘rsatilgan, farq jamiyat sharoiti bilan bog‘langan."),
    ("Tahliliy", 3, "Dalil taxmindan ajratilgan, manbaning cheklovi aytilgan."),
    ("Empatik", 3, "Qaror rassomning o‘z davri sharoitidan kelib chiqib asoslangan."),
    ("Faoliyatli", 2, "Raqamli eksponat bilan mustaqil ishlangan, lekin real muzeydagi kuzatuv yo‘q."),
    ("Refleksiv", 3, "O‘z xatosini topgan va tuzatishini ko‘rsatgan."),
]


def register_namuna(app):
    @app.route("/namuna-portfolio")
    def namuna_portfolio():
        return render_template("namuna.html", ishlar=ISHLAR, baho=BAHO, jami=sum(b for _, b, _ in BAHO))
