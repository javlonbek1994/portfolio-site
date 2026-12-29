"""Raqamli eksponatlar to'plami. Rasm va ma'lumot: Cleveland Museum of Art, Open Access (CC0)."""
from flask import abort, render_template, request

CDN = "https://openaccess-cdn.clevelandart.org/{0}/{0}_{1}.jpg"
DAVRLAR = ("VII–X asrlar", "XV asr", "XVI asr", "XVIII–XIX asrlar")

# nuqta: (chapdan %, yuqoridan %, savol)
_E = [
    dict(slug="sugd-kiyimi", raqam="1996.2.1", nom="Marvarid halqa ichida o‘rdaklar tasvirlangan bolalar kiyimi",
         sana="VIII asr", davr=0, tur="Kiyim", joy="Ehtimol, Sug‘d (hozirgi O‘zbekiston hududi); astari Xitoy, Tan sulolasi",
         material="Ipak, murakkab to‘qima (samit)", olcham="Yelka kengligi 84,5 sm, uzunligi 51,4 sm",
         malum="Ustki matosi sug‘d ipagi, astari esa Xitoy ipagi deb ko‘rsatilgan. Doiralar ichida juft o‘rdaklar bor.",
         ochiq="Muzey kelib chiqishini “ehtimol” deb yozadi. Buyum qayerda va kim uchun tikilgani aniq emas.",
         nuqta=[(38, 58, "Doira ichidagi tasvirni ko‘ring. Bir xil shakl necha marta takrorlangan va bu nimani bildirishi mumkin?"), (50, 12, "Yoqasi va old qismi qanday tikilgan? Bu kiyim kundalikmi yoki tantanalimi, qanday dalil kerak?")],
         muammo="Bitta kiyimda ikki mamlakat matosi uchraydi. Bu savdo aloqalariga yetarli dalil bo‘la oladimi?"),
    dict(slug="hikmatli-idish", raqam="1996.298", nom="Hikmatli yozuvli idish (albarello)",
         sana="X asr", davr=0, tur="Sopol", joy="Samarqand, Somoniylar davri (819–1005)",
         material="Sopol, sir ostiga bezak", olcham="Balandligi 13 sm, diametri 9,7 sm",
         malum="Bunday kichik idishlarda dorishunoslar malham saqlagan. Sirtida arabcha hikmatli so‘z yozilgan.",
         ochiq="Aynan shu idishda nima saqlangani va uning egasi kim bo‘lgani ma’lum emas.",
         nuqta=[(39, 61, "Yozuv idishning qaysi qismini egallagan? U bezakmi, xabarmi yoki ikkalasimi?"), (64, 29, "Sirning ko‘chgan joylari nimani ko‘rsatadi: uzoq ishlatilganinimi yoki yer ostida yotganinimi?")],
         muammo="Dorishunos idishiga nega hikmatli so‘z yozilgan bo‘lishi mumkin?"),
    dict(slug="ikki-qushli-kosa", raqam="1969.300", nom="Ikki qushli kosa",
         sana="X asr", davr=0, tur="Sopol", joy="Nishopur (Eron) yoki Samarqand, Somoniylar davri",
         material="Sopol, angob bilan chizilgan bezak, sir", olcham="7,6 × 25 sm",
         malum="Oq angob ustida bir-biriga qaragan ikki qush. Har bir qush tanasida “baraka” so‘zining bezakli yozuvi bor.",
         ochiq="Kosa Nishopurda yoki Samarqandda yasalgani aniqlanmagan.",
         nuqta=[(34, 45, "Qush tanasidagi chiziqlarni kattalashtiring. Bezakni yozuvdan qanday ajratasiz?"), (65, 74, "Yoriq va ulangan joylar bor. Buyum qayta tiklangan bo‘lsa, bu xulosaga qanday ta’sir qiladi?")],
         muammo="Ikki shahar kulolchiligi bir-biriga shu qadar o‘xshash bo‘lsa, buning sababi nimada?"),
    dict(slug="hofiz-bitigi", raqam="2013.347.b", nom="Xattotlik mashqlari va Hofiz she’rlari",
         sana="1575–1576-yillar", davr=2, tur="Qo‘lyozma va miniatyura", joy="Buxoro",
         material="Qog‘oz, bo‘yoq, siyoh va oltin", olcham="28 × 23,8 sm",
         malum="Forscha she’r yozilgan, xattot imzo qo‘ygan sahifa. Keyinchalik Hindistondagi britaniyalik kolleksioner uchun albomga joylangan.",
         ochiq="Sahifa dastlab qanday maqsadda yozilgani: mashqmi, sovg‘ami yoki buyurtmami, ochiq savol.",
         nuqta=[(50, 48, "Asosiy bitik atrofini ko‘ring. Yozuvga qancha joy, bezakka qancha joy ajratilgan?"), (9, 50, "Keng ko‘k hoshiya yozuv bilan bir vaqtda paydo bo‘lganmi? Buni qanday tekshirish mumkin?")],
         muammo="Qo‘lyozma keyin boshqa albomga joylangan. Manbaning keyingi taqdiri uning ma’nosini qanday o‘zgartiradi?"),
    dict(slug="bobur-uchrashuvi", raqam="1971.85", nom="Boburning Sulton Ali mirzo bilan Ko‘hak daryosi bo‘yidagi uchrashuvi",
         sana="1590-yillar atrofida", davr=2, tur="Qo‘lyozma va miniatyura", joy="Hindiston, Boburiylar davri, Akbar uchun yaratilgan",
         material="Qog‘oz, bo‘yoq va oltin", olcham="Tasvir 28 × 16,5 sm",
         malum="“Boburnoma” nusxasidagi rasm. Unda 1496-yilgi uchrashuv tasvirlangan: ikkala tomon ham Samarqandni egallamoqchi edi.",
         ochiq="Rassom voqeani o‘zi ko‘rmagan. Kiyim, qurol va manzara qaysi davrni aks ettirishi tahlil talab qiladi.",
         nuqta=[(58, 76, "Daryo qanday tasvirlangan? Rassom bu joyni ko‘rganmi yoki matnga tayanganmi?"), (66, 23, "Odamlar qanday joylashtirilgan? Kim muhim ekanini rassom nima orqali bildirgan?")],
         muammo="Rasm voqeadan qariyb yuz yil keyin, Boburning nevarasi Akbar uchun chizilgan. U 1496-yilga dalilmi yoki 1590-yillargami?"),
    dict(slug="ikat-parda", raqam="2006.150", nom="Ikat (abr) devor pardasi",
         sana="1800–1850-yillar", davr=3, tur="To‘qimachilik", joy="Buxoro",
         material="Ipak va paxta, abrbandlik usuli", olcham="211,8 × 142,2 sm",
         malum="Besh bo‘lak matodan tikilgan. Shahar uylarining mehmonxonasiga mo‘ljallangan, naqshida tumor va palmetta shakllari bor.",
         ochiq="Naqshlar egasi uchun himoya ma’nosini bildirganmi yoki odatiy bezak bo‘lganmi, buyumning o‘zidan bilib bo‘lmaydi.",
         nuqta=[(50, 47, "Naqsh qirralari nega xira? Bu xatomi yoki usulning o‘ziga xosligimi?"), (28, 44, "Rang nechta? Ko‘p rangli ipak matoning narxi haqida nima deyish mumkin?")],
         muammo="Bu parda XIX asr boshidagi Buxoro shahar xonadonining boyligiga dalil bo‘la oladimi?"),
    dict(slug="shahrisabz-sozanasi", raqam="2016.89", nom="Gul naqshli so‘zana",
         sana="1800–1850-yillar", davr=3, tur="To‘qimachilik", joy="Janubi-g‘arbiy O‘zbekiston, Shahrisabz",
         material="Paxta mato, ipak kashta", olcham="227,3 × 177,8 sm",
         malum="Olti bo‘lak matoga tikilgan. Bunday so‘zanalarni ayollar sep va tantanalar uchun tikkan. Kanda xayol va bosma choklari ishlatilgan.",
         ochiq="Tikuvchilarning ismi yozilmagan. Naqshni kim chizgani ham noma’lum.",
         nuqta=[(50, 50, "Markaziy gulni kattalashtiring. Undan tarqalgan shoxlar to‘liq simmetrikmi?"), (10, 36, "Hoshiya va o‘rta qism naqshini solishtiring. Bir qo‘l tikkanmi yoki bir necha kishi?")],
         muammo="So‘zana XIX asr ayollari mehnati haqida nimani aytadi, nimani aytmaydi?"),
    dict(slug="shahrisabz-xalati", raqam="1916.1412", nom="Kashtali erkaklar xalati",
         sana="XIX asr oxiri", davr=3, tur="Kiyim", joy="Shahrisabz",
         material="Ipak kashta, iroqi (kresti) chok", olcham="150 × 218,4 sm",
         malum="Naqsh chizilgan, qismlarga bo‘lib tikilgan va qayta yig‘ilgan. Uslubi kasbiy ustaxona ishiga xos.",
         ochiq="Xalatni kim kiygani va u sovg‘a bo‘lgan-bo‘lmagani ko‘rsatilmagan.",
         nuqta=[(41, 70, "Yirik naqsh ikki tomonda bir xilmi? Farqi nimani bildirishi mumkin?"), (51, 45, "Hoshiya tasmasi va asosiy mato qanday farq qiladi?")],
         muammo="Uyda tikilgan so‘zana va ustaxonada tikilgan xalat XIX asr hunarmandchiligi haqida qanday turli dalil beradi?"),
    dict(slug="buxoro-munisagi", raqam="2009.267", nom="Ayollar munisagi",
         sana="1850–1875-yillar", davr=3, tur="Kiyim", joy="Buxoro",
         material="Ipak, baxmal ikat", olcham="132,1 × 150 sm",
         malum="Ayollar to‘y va hayotning boshqa muhim marosimlarida kiygan. Naqshida o‘simlik, anor va qo‘chqor shoxi shakllari bor.",
         ochiq="Aynan qaysi marosimda va kim kiygani noma’lum.",
         nuqta=[(50, 49, "Markazdagi doiralarni ko‘ring. Naqshni nom bilan atash uchun qanday qo‘shimcha manba kerak?"), (28, 85, "Yon kesmalar nega qilingan? Bu kiyimning vazifasi haqida nima deydi?")],
         muammo="Kiyim naqshi egasining ijtimoiy holatiga ishonchli dalil bo‘la oladimi?"),
    dict(slug="marvaridli-sirgalar", raqam="1916.278", nom="Marvaridli bir juft sirg‘a",
         sana="XVIII–XIX asrlar", davr=3, tur="Zargarlik", joy="O‘zbekiston",
         material="Oltin suvi yuritilgan kumush, marvarid, oltin munchoq, billur", olcham="Har birining uzunligi 13,4 sm atrofida",
         malum="Muzey yozuvida material va taxminiy davr ko‘rsatilgan, tavsif matni yo‘q.",
         ochiq="Qaysi shaharda yasalgani, ustasi va egasi yozilmagan.",
         nuqta=[(32, 68, "Yirik tosh va mayda munchoqlar qanday mahkamlangan?"), (32, 17, "Ilgagi quloqqa taqilganmi yoki bosh kiyimga osilganmi? Buni qanday tekshirasiz?")],
         muammo="Muzey yozuvi juda qisqa. Manba haqida ma’lumot kam bo‘lsa, tarixchi ishni nimadan boshlaydi?"),
    dict(slug="sugd-kumush-idishlari", raqam="1988.67", nom="Kumush ziyofat idishlari: ko‘za, qadah va shoxsimon idish",
         sana="VII asr oxiri – VIII asr boshi", davr=0, tur="Zargarlik", joy="Markaziy Osiyo (Sug‘d) yoki Tibet",
         material="Kumush, zarhal qoplama", olcham="Ko‘za 22,9 sm, qadah 10,2 × 10,2 sm",
         malum="Uch idishda uzum novdasi, marjonsimon hoshiya, haqiqiy va afsonaviy jonzotlar bor. Muzey uslubini sug‘d zargarlari ishiga o‘xshatadi.",
         ochiq="Sug‘dda yoki Tibetda yasalgani aniq emas. Ziyofat uchunmi yoki qabrga qo‘yish uchunmi, bu ham taxmin.",
         nuqta=[(17, 65, "Ko‘za sirtidagi tasvirlarni ko‘ring. Qaysi jonzotlarni taniysiz va qaysi biri afsonaviy?"), (58, 83, "Shoxsimon idish hayvon boshi bilan tugaydi. Undan qanday ichilgan bo‘lishi mumkin?")],
         muammo="Uslub o‘xshashligi buyum Sug‘dda yasalganiga yetarli dalilmi yoki usta ko‘chib ishlagan bo‘lishi ham mumkinmi?"),
    dict(slug="hushang-hikoyasi", raqam="1931.452.a", nom="“Majma’ at-tavorix”dan Hushang hikoyasi",
         sana="1425–1450-yillar", davr=1, tur="Qo‘lyozma va miniatyura", joy="Hirot, Temuriylar davri",
         material="Qog‘oz, bo‘yoq, siyoh va oltin", olcham="42 × 32 sm",
         malum="Hofizi Abru tarixiy asarining varag‘i. Matn, qizil sarlavha va taxtdagi hukmdor tasviri bitta sahifada berilgan.",
         ochiq="Hushang rivoyatdagi shoh. Rassom uni qaysi namunaga qarab chizgani yozilmagan.",
         nuqta=[(58, 55, "Qizil sarlavha matnni qanday bo‘lgan? U o‘quvchiga nima uchun kerak?"), (60, 73, "Hukmdor va atrofidagilarning o‘tirishi, kiyimi nimani bildiradi?")],
         muammo="Rivoyatdagi shoh tarix kitobiga kiritilgan. XV asr tarixchisi uchun “tarix” nimani anglatgan?"),
    dict(slug="shoh-qabuli", raqam="1945.169.b", nom="“Shohnoma”dan manzarada shoh qabuli",
         sana="1444-yil", davr=1, tur="Qo‘lyozma va miniatyura", joy="Sheroz (Eron), Temuriylar davri",
         material="Qog‘oz, bo‘yoq, siyoh va oltin", olcham="32,5 × 22,1 sm",
         malum="Ochiq havodagi qabul marosimi: chodir, dasturxon ustidagi oq-ko‘k idishlar va turli bosh kiyimdagi mehmonlar ko‘rinadi.",
         ochiq="Bu aniq bir qabulmi yoki umumiy saroy manzarasimi, tasvirning o‘zidan bilib bo‘lmaydi.",
         nuqta=[(69, 56, "Oq-ko‘k idishlarga qarang. Ular qaysi mamlakat bilan aloqani ko‘rsatishi mumkin?"), (70, 25, "Chodir ostida kim o‘tiribdi? Uning mavqeini rassom qanday ajratgan?")],
         muammo="Doston uchun chizilgan rasm XV asr saroy hayotiga dalil bo‘la oladimi?"),
    dict(slug="guliston-varagi", raqam="2006.148.a", nom="Sa’diy “Guliston”idan varaq",
         sana="Matn 1475–1500-yillar, hoshiya 1550-yil atrofida", davr=1, tur="Qo‘lyozma va miniatyura", joy="Hirot, Temuriylar davri",
         material="Qog‘oz, siyoh, bo‘yoq va oltin", olcham="30 × 19 sm",
         malum="O‘rtadagi matn va atrofidagi zarhal hoshiya turli vaqtda ishlangan. Hoshiyada tovus va o‘simlik naqshlari bor.",
         ochiq="Hoshiyani kim buyurtma qilgani va eski matn nega qayta bezatilgani yozilmagan.",
         nuqta=[(62, 50, "Matn atrofidagi chegarani ko‘ring. Yozuv va hoshiya alohida qog‘ozdami?"), (22, 30, "Hoshiyadagi tovusni toping. Bezak matn mazmuni bilan bog‘liqmi?")],
         muammo="Bitta varaqda ikki davr izi bor. Manbaning sanasini qanday yozish to‘g‘ri bo‘ladi?"),
    dict(slug="shoh-qarorgohi", raqam="1944.490.a", nom="Shoh qarorgohi oldida (tugallanmagan sahifa)",
         sana="1485-yil atrofida", davr=1, tur="Qo‘lyozma va miniatyura", joy="Afg‘oniston yoki Eron, Temuriylar davri",
         material="Qog‘oz, siyoh, bo‘yoq va oltin", olcham="27 × 17,2 sm",
         malum="Sahifaning bir qismi bo‘yalgan, bir qismi chizgi holida qolgan. Shu sababli rassomning ish tartibi ko‘rinadi.",
         ochiq="Ish nega to‘xtagani va aynan qayerda chizilgani ma’lum emas.",
         nuqta=[(25, 30, "Chapdagi chizgi holidagi odamlarga qarang. Rassom avval nimani chizgan?"), (75, 52, "Naqshli ko‘k qism to‘liq bo‘yalgan. Nega ish shu yerdan boshlangan bo‘lishi mumkin?")],
         muammo="Tugallanmagan asar tugallanganidan ko‘ra ko‘proq ma’lumot bera oladimi?"),
    dict(slug="termizlik-savdogar", raqam="1962.279.269.b", nom="“To‘tinoma”dan termizlik savdogar hikoyasi",
         sana="1560-yil atrofida", davr=2, tur="Qo‘lyozma va miniatyura", joy="Hindiston, Boburiylar davri, Akbar saroyi",
         material="Qog‘oz, bo‘yoq, siyoh va oltin", olcham="20,3 × 14 sm",
         malum="Hikoyada termizlik savdogar to‘ti va maynani Ubaydga olib boradi. Rasm matn orasiga joylashtirilgan.",
         ochiq="Savdogar adabiy qahramon. Hikoya haqiqiy voqeaga tayanganmi, noma’lum.",
         nuqta=[(21, 66, "Qafasdagi qushni toping. U hikoyada qanday vazifa bajaradi?"), (50, 8, "Matn rasmning tepasi va pastida. Rasmni matnsiz tushunish mumkinmi?")],
         muammo="Hind qo‘lyozmasida Termiz savdogari uchraydi. Bu shaharning XVI asrdagi shuhratiga dalilmi yoki eski hikoyaning takrorimi?"),
    dict(slug="chigatoy-bosh-kiyimi", raqam="1920.1967", nom="Chig‘atoy bosh kiyimidagi ayol portreti",
         sana="1740–1750-yillar", davr=3, tur="Qo‘lyozma va miniatyura", joy="Hindiston, Boburiylar davri",
         material="Qog‘oz, bo‘yoq va oltin", olcham="9,5 × 7,4 sm",
         malum="Muzey nomida bosh kiyim “chig‘atoycha” deb atalgan. Ayol qo‘lida kichik yashil piyola bor.",
         ochiq="Ayolning ismi yozilmagan. Portret haqiqiy shaxsnikimi yoki umumiy obrazmi, aniq emas.",
         nuqta=[(62, 28, "Baland bosh kiyimni ko‘ring. U XVIII asr Hindistonida nimani eslatgan bo‘lishi mumkin?"), (16, 57, "Qo‘ldagi piyola tasodifiymi yoki obrazning bir qismimi?")],
         muammo="Boburiylar Hindistonda ikki asrdan keyin ham Turon an’anasini nega saqlagan?"),
    dict(slug="buxoro-sozanasi", raqam="1940.598", nom="Buxoro so‘zanasi",
         sana="XVIII asr", davr=3, tur="To‘qimachilik", joy="Buxoro",
         material="Mato, ipak kashta", olcham="166,4 × 101,6 sm",
         malum="Atrofida gulli hoshiya, burchaklarida guldasta, o‘rtasida ikkita cho‘zinchoq gulli buta bor.",
         ochiq="Kim tikkani va qaysi xonadonga tegishli bo‘lgani yozilmagan.",
         nuqta=[(34, 50, "O‘rtadagi ikki butani solishtiring. Ular aynan bir xilmi?"), (89, 37, "Hoshiya gullari takrorlanadimi? Farqini toping.")],
         muammo="Bu so‘zanani Shahrisabz so‘zanasi bilan solishtiring. Farq shahar uslubidanmi yoki davr o‘zgarishidanmi?"),
    dict(slug="ayollar-yopinchigi", raqam="1916.1468", nom="Ayollar kashtali yopinchig‘i",
         sana="XIX asr", davr=3, tur="Kiyim", joy="Buxoro",
         material="Paxta mato, ipak kashta", olcham="112,4 × 58,4 sm",
         malum="Sariq matoga qator-qator o‘simlik naqshi tikilgan. Bo‘yin qismida to‘q qizil naqshli bo‘lak ajratilgan.",
         ochiq="Kim, qaysi yoshda va qanday holatda kiygani ko‘rsatilmagan.",
         nuqta=[(50, 28, "Bo‘yin qismidagi qizil bo‘lak nega ajratib ishlangan?"), (32, 60, "Naqsh qatorlarini sanang. Tartib nimani bildirishi mumkin?")],
         muammo="Kiyim rangi va naqshidan egasining yoshini aniqlash mumkin degan fikrni qanday manba bilan tekshirasiz?"),
    dict(slug="qoraqalpoq-koylagi", raqam="2016.50", nom="Ayollar kashtali ko‘k libosi",
         sana="XIX asr oxiri", davr=3, tur="Kiyim", joy="Qoraqalpog‘iston, Xorazm vohasi",
         material="Qo‘lda yigirilgan paxta, nil bo‘yoq, ipak kashta", olcham="119,4 × 158,1 sm",
         malum="To‘q ko‘k matoda qizil doirasimon gullar bor. Yeng uchlari ayniqsa zich kashta bilan qoplangan.",
         ochiq="Tikuvchining ismi va libos aynan qaysi marosimda kiyilgani yozilmagan.",
         nuqta=[(43, 54, "Quyoshga o‘xshash gullarni ko‘ring. Ma’nosini aniqlash uchun kimdan yoki qayerdan so‘raysiz?"), (11, 13, "Nega yeng uchi eng zich tikilgan?")],
         muammo="Buxoro va Qoraqalpog‘iston kiyimlarini solishtiring. Hudud farqi nimada ko‘rinadi?"),
    dict(slug="baxmal-ikat", raqam="2006.153", nom="Baxmal ikat (abr) bo‘lagi",
         sana="1875–1900-yillar", davr=3, tur="To‘qimachilik", joy="Buxoro",
         material="Ipak, abrbandlik usulidagi baxmal", olcham="69,2 × 33,7 sm",
         malum="Oq, qizil va yashil romb shakllari sariq yo‘llar bilan ajratilgan. Baxmal ikat uchun ip oldindan bo‘yalib, keyin to‘qiladi.",
         ochiq="Bo‘lak qaysi buyumdan qolgani noma’lum: kiyimmi, yopinchiqmi yoki pardami.",
         nuqta=[(27, 51, "Romb qirralari aniqmi yoki xirami? Buning sababi nimada?"), (74, 51, "Ikki yonma-yon naqshni solishtiring. Ular bir xil chiqqanmi?")],
         muammo="Bu mato Rossiya fabrika mollari kirib kelgan davrda to‘qilgan. Qo‘l mehnati nega saqlanib qolgan?"),
]
for _x in _E:
    _x["rasm"] = CDN.format(_x["raqam"], "web")
    _x["katta"] = CDN.format(_x["raqam"], "print")
    _x["havola"] = "https://clevelandart.org/art/" + _x["raqam"]
    _x["davr_nomi"] = DAVRLAR[_x["davr"]]
_E.sort(key=lambda x: x["davr"])
EKSPONAT = {x["slug"]: x for x in _E}
TURLAR = sorted({x["tur"] for x in _E})


def tanlangan():
    """?e=...&e2=... orqali tanlangan eksponatlar."""
    r = []
    for k in ("e", "e2"):
        x = EKSPONAT.get(request.args.get(k, ""))
        if x and x not in r:
            r.append(x)
    return r


def register_eksponatlar(app):
    @app.route("/eksponatlar")
    def eksponatlar():
        return render_template("eksponatlar.html", eks=_E, davrlar=DAVRLAR, turlar=TURLAR)

    @app.route("/eksponatlar/<slug>")
    def eksponat(slug):
        x = EKSPONAT.get(slug)
        if x is None:
            abort(404)
        return render_template("eksponat.html", x=x, eks=_E)
