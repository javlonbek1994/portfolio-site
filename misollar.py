"""Muzey misollari: doimiy muzeylar asosidagi metodik namunalar (/misollar).

Rasmlar Wikimedia Commons'dan, har birining muallifi va litsenziyasi ko'rsatiladi.
Namunalar talaba ishi yoki tajriba-sinov natijasi emas.
"""
from flask import abort, render_template

T = "https://thumb.wikimedia.org/wikipedia/commons/thumb/"
U = "https://upload.wikimedia.org/wikipedia/commons/"
C = "https://commons.wikimedia.org/wiki/File:"
SAVOLLAR = ("Kim yaratgan?", "Nima uchun yaratgan?", "Kim uchun yaratgan?", "Nimaga dalil bo‘la oladi?", "Nimaga dalil bo‘lolmaydi?")


def _r(url, fayl, izoh, muallif, lits):
    return dict(url=url, havola=C + fayl, izoh=izoh, muallif=muallif, lits=lits)


_M = [
    dict(slug="behbudiy", nom="Mahmudxo‘ja Behbudiy uy-muzeyi", joy="Samarqand shahri, Mirsaid Baraka ko‘chasi, 47-uy",
         mavzu="Jadidchilik: matbuot va dunyoviy bilim", davr="XIX asr oxiri – XX asr boshi", eksponat="Noshirlik dastgohi va qo‘lda yasalgan globus",
         rasm=[_r(U + "e/e0/Noshirlik.png", "Noshirlik.png", "Muzeydagi noshirlik dastgohi", "Shamsiddin RS", "CC BY-SA 4.0"),
               _r(T + "8/81/Oyina_Cover.jpg/960px-Oyina_Cover.jpg", "Oyina_Cover.jpg", "“Oyina” jurnalining birinchi soni muqovasi", "E. Allworth nashridan", "jamoat mulki"),
               _r(T + "2/21/Muzey.png/960px-Muzey.png", "Muzey.png", "Uy-muzeyning tashqi ko‘rinishi", "Shamsiddin RS", "CC BY-SA 4.0")],
         savol="Jadidlar jamiyatni qaysi vositalar bilan o‘zgartirmoqchi bo‘lgan?",
         gipoteza="Asosiy vosita maktab va matbuot bo‘lgan.",
         dalil=["Qo‘lda harakatlanadigan toshbosma dastgoh. Yozuvi: “FORSTE & TROMM LEIPZIG”. Germaniyada ishlangan, Turkistonga Eron orqali keltirilgan.",
                "“Samarqand” gazetasining 45-soni va “Oyina” jurnalining bir necha soni. Gazeta 1913-yil aprelda, jurnal 1913-yil 20-avgustda chiqa boshlagan.",
                "Archa qipig‘i va tut yog‘ochidan yasalgan globus. Tadqiqotda muallifi Xo‘ja Yusuf Mirfayozov, yili hijriy 1313 (1895) deb ko‘rsatilgan."],
         manba="Globus",
         javob=["Xo‘ja Yusuf Mirfayozov (1842–1924). Ismi globusning o‘ziga arab yozuvida bitilgan.",
                "Yer yuzini: qit’a, okean, dengiz va tog‘larni ko‘rsatish uchun. Ekvatorida o‘n ikki burj belgisi ham bor.",
                "Aniq ma’lum emas. Bilimga qiziqqan ziyolilar yoki o‘quvchilar uchun bo‘lishi mumkin. Bu hozircha taxmin.",
                "1895-yilda mahalliy usta zamonaviy geografik bilimdan xabardor bo‘lganiga.",
                "Barcha jadid maktablarida globus ishlatilganiga. Yili 1895 bo‘lgani uchun Behbudiy 1903-yilda ochgan maktabga ham o‘zicha dalil bo‘lolmaydi."],
         qiyos="Globusni muzeyda ko‘rsatilgan “Matqali jug‘rofiya umroni” geografiya darsligi bilan solishtirish kerak. Dastgohni esa “Samarqand” gazetasi bilan: gazeta 45-sondan keyin mablag‘ yetishmagani uchun to‘xtagan.",
         xulosa="Taxmin qisman tasdiqlandi. Matbuot vosita bo‘lganini gazeta va jurnal bevosita isbotlaydi. Globus dunyoviy bilimga qiziqishni ko‘rsatadi, lekin maktabda ishlatilganini isbotlamaydi.",
         tekshir="“Oyina” aynan shu dastgohda bosilganmi? Dastgohning muzeyda turishi bunga yetarli emas. Jurnaldagi bosmaxona nomi va muzeyning kirim daftarini ko‘rish kerak.",
         empatiya="1913-yildagi noshir nimadan xavotirlangan? Ruxsatnoma, senzura, mablag‘ va obunachi. Muzeyda harbiy gubernatorga yozilgan arizalardan namunalar bor.",
         dars="9-sinf, 15 daqiqa. O‘quvchi dastgoh rasmini ko‘radi, “Ko‘raman – O‘ylayman – So‘rayman” varag‘ini to‘ldiradi va bitta gazeta nega yopilganiga dalil topadi.",
         manbalar=[("O‘tish davri tarixida yorug‘ bir chiroq, “Yangi O‘zbekiston”, 25.06.2026", "https://yuz.uz/uz/news/tis-davri-tarixida-erug-bir-ciroq"),
                   ("F. Mirhakimova. Mahmudxo‘ja Behbudiy uy-muzeyi tarixi, 2023, 27–31-betlar", "http://scienceproblems.uz/index.php/journal/article/download/1276/1140/1147"),
                   ("Samarqand muzeylari: manzil va ish vaqti", "https://www.afisha.uz/uz/tourism/2025/05/17/museum")]),
    dict(slug="avloniy", nom="Abdulla Avloniy yodgorlik muzeyi", joy="Toshkent shahri",
         mavzu="Jadid teatri va yangi usul darsligi", davr="1908–1917-yillar", eksponat="“Turon” truppasi afishasi va “Ikkinchi muallim” darsligi",
         rasm=[_r(U + "4/4f/Turon_troupe_poster%2C_Khujand%2C_June_1915_%28Abdulla_Avloniy_Memorial_Museum%29.jpg", "Turon_troupe_poster,_Khujand,_June_1915_(Abdulla_Avloniy_Memorial_Museum).jpg", "Xo‘janddagi spektakllar afishasi, 1915-yil iyun", "Abdulla Avloniy yodgorlik muzeyi to‘plami", "jamoat mulki"),
               _r(T + "b/bb/Ikkinchi_muallim_by_Abdulla_Avloniy%2C_title_page_%28Abdulla_Avloniy_Memorial_Museum%29.jpg/960px-Ikkinchi_muallim_by_Abdulla_Avloniy%2C_title_page_%28Abdulla_Avloniy_Memorial_Museum%29.jpg", "Ikkinchi_muallim_by_Abdulla_Avloniy,_title_page_(Abdulla_Avloniy_Memorial_Museum).jpg", "“Ikkinchi muallim”, ikkinchi nashr, hijriy 1333 (1914–1915)", "Abdulla Avloniy yodgorlik muzeyi to‘plami", "jamoat mulki"),
               _r(T + "0/02/Abdulla_Avloniy_Memorial_Museum%2C_main_exhibition_hall.jpg/960px-Abdulla_Avloniy_Memorial_Museum%2C_main_exhibition_hall.jpg", "Abdulla_Avloniy_Memorial_Museum,_main_exhibition_hall.jpg", "Muzeyning asosiy zali, 2024", "B. Erkayev, Ch. Raimberdiyev", "CC BY-SA 4.0")],
         savol="Teatr jadidlar uchun ko‘ngilochar tomoshami yoki ma’rifat vositasimi?",
         gipoteza="Teatr ma’rifat vositasi bo‘lgan.",
         dalil=["1915-yil 1–3-iyunda Xo‘jandda uchta spektakl qo‘yilgani haqidagi afisha. Ular orasida Behbudiyning “Padarkush” dramasi bor.",
                "Afishada Avloniy aktyorlar qatorida yozilgan. Matni ikki tilda: rus tilida va arab yozuvidagi o‘zbek tilida.",
                "Avloniyning yangi usul maktablari uchun yozgan “Ikkinchi muallim” o‘qish kitobi."],
         manba="Afisha",
         javob=["Spektakl tashkilotchilari. Muallifi ko‘rsatilmagan.",
                "Tomoshabin yig‘ish uchun. Tushumning yarmi Qizil Xochga mo‘ljallangan.",
                "Xo‘jand aholisi uchun. Ikki tilda yozilgani turli tomoshabin kutilganini bildiradi.",
                "“Padarkush” 1915-yilda Samarqanddan tashqarida ham qo‘yilganiga yoki qo‘yilishi rejalashtirilganiga.",
                "Spektakl haqiqatan o‘tganiga, unga qancha odam kelganiga va tomoshabin qanday xulosa chiqarganiga."],
         qiyos="Afishani darslik bilan solishtirish kerak. Ikkalasini bir muallif yaratishda qatnashgan: biri maktab o‘quvchisiga, ikkinchisi kattalarga qaratilgan.",
         xulosa="Taxmin asosli. Sahnaga ta’lim mavzusidagi drama chiqarilgan. Lekin tushumning yarmi xayriyaga ketgani teatrning ijtimoiy vazifasi ham bo‘lganini ko‘rsatadi.",
         tekshir="Spektakl o‘tganini davr gazetalaridagi xabar yoki taqriz bilan tekshirish kerak.",
         empatiya="1915-yilda birinchi marta teatrga kelgan xo‘jandlik otaning o‘rnida bo‘ling. “Padarkush”dagi ilmsiz o‘g‘il taqdiri unga qanday ta’sir qilgan bo‘lishi mumkin?",
         dars="9-sinf, 15 daqiqa. O‘quvchilar afishadan to‘rt fakt topadi: sana, joy, asar, maqsad. Keyin “afisha nimani aytmaydi?” degan savolga javob yozadi.",
         manbalar=[("Afisha haqida muzey to‘plami ma’lumoti", C + "Turon_troupe_poster,_Khujand,_June_1915_(Abdulla_Avloniy_Memorial_Museum).jpg"),
                   ("“Ikkinchi muallim” haqida muzey to‘plami ma’lumoti", C + "Ikkinchi_muallim_by_Abdulla_Avloniy,_title_page_(Abdulla_Avloniy_Memorial_Museum).jpg")]),
    dict(slug="ibrat", nom="Is’hoqxon Ibrat muzeyi", joy="Namangan viloyati, To‘raqo‘rg‘on tumani, G‘oyibnazar qozi madrasasi",
         mavzu="Namangan jadidlari va bosmaxona", davr="XX asr boshi", eksponat="Ibrat kitoblari, sayohat xaritasi va shaxsiy buyumlari",
         rasm=[_r(T + "c/c0/Is%CA%BChoqxon_Ibrat_nomidagi_bog%CA%BB.jpg/960px-Is%CA%BChoqxon_Ibrat_nomidagi_bog%CA%BB.jpg", "Is%CA%BChoqxon_Ibrat_nomidagi_bog%CA%BB.jpg", "Is’hoqxon Ibrat majmuasi, To‘raqo‘rg‘on", "Maftuna Rasulova", "CC0")],
         savol="To‘raqo‘rg‘ondek kichik joyda bosmaxona qanday paydo bo‘lgan?",
         gipoteza="Uni Ibratning shaxsiy tashabbusi yuzaga keltirgan.",
         dalil=["Ibrat asarlari: “Lug‘ati sitta al-sina”, “Jome’ ul-xutut”, “Tarixi Farg‘ona” va boshqalar.",
                "Ibrat sayohatlari aks etgan xarita.",
                "Oilasi topshirgan buyumlar: hassa, yog‘och qalamdon, mis obdasta, yigiruv charxi."],
         manba="“Jome’ ul-xutut” (Yozuvlar majmuasi), 1912",
         javob=["Is’hoqxon Ibrat. Kitob uning o‘z bosmaxonasi “Matbaai Is’hoqiya”da bosilgan.",
                "Dunyo yozuvlari tarixi va turlarini tushuntirish uchun.",
                "Turkistondagi o‘qimishli kitobxonlar uchun.",
                "1912-yilda To‘raqo‘rg‘ondagi bosmaxona turli yozuv namunalari bor kitobni bosa olganiga.",
                "Bosmaxona qaysi yili ochilganiga va kitob qancha odamga yetib borganiga."],
         qiyos="Bosmaxona ochilgan yil manbalarda turlicha: 1905, 1907 va 1908. Ko‘p manba 1908-yilni ko‘rsatadi, jadidlar.uz uni “1908-yil dekabr” deb aniqlashtiradi. Talaba shu farqni o‘zi topib izohlaydi.",
         xulosa="Taxmin asosli, lekin to‘liq emas. Ibrat dastgohni Orenburgdan qarzga olgan, Qo‘qongacha poyezdda, keyin tuyalarda keltirgan. Unga do‘stlari Husayn Makayev va Abdurauf Shahidiy yordam bergan.",
         tekshir="Bosmaxona ochilgan aniq yilni ruxsatnoma hujjati yoki birinchi bosilgan kitobning titul varag‘i hal qiladi.",
         empatiya="Ibrat dastgohni o‘n yil bo‘lib to‘lash sharti bilan olgan. Shunday qarzga kirgan odamni nima undagan?",
         dars="9–10-sinf, 15 daqiqa. O‘quvchilarga uch xil sana yozilgan uch parcha beriladi. Vazifa: qaysi biriga ko‘proq ishonasiz va nega?",
         manbalar=[("To‘raqo‘rg‘on to‘rasi to‘g‘risinda, “Jadid” gazetasi, 08.11.2024", "https://jadid.uz/toraqorgon-torasi-togrisinda/"),
                   ("Is’hoqxon Ibrat, jadidlar.uz (1908-yil dekabr)", "https://jadidlar.uz/jadidlar/33"),
                   ("Xalq kutubxonasi tashkil qilgan ziyoli, oyina.uz (1907–1908)", "https://oyina.uz/uz/article/106"),
                   ("Ishoqxon Ibrat hayoti va ijodi (1905)", "https://oz.sputniknews.uz/20231024/ishoqxon-ibrat-biografiya-40289552.html")]),
    dict(slug="afrosiyob", nom="Afrosiyob muzeyi", joy="Samarqand shahri, Afrosiyob shaharchasi",
         mavzu="Ilk o‘rta asrlar: Sug‘d diplomatiyasi", davr="VII asr", eksponat="“Elchilar zali” devoriy suratlari",
         rasm=[_r(T + "e/ee/Afrasiab_murals_Afrasiab_Museum_Samarkand_Uzbekistan_May_2026_Ph_Khusen_Rustamov-_14.jpg/960px-Afrasiab_murals_Afrasiab_Museum_Samarkand_Uzbekistan_May_2026_Ph_Khusen_Rustamov-_14.jpg", "Afrasiab_murals_Afrasiab_Museum_Samarkand_Uzbekistan_May_2026_Ph_Khusen_Rustamov-_14.jpg", "Devoriy surat, 2026-yil may", "Xusen Rustamov (Koshkinhome)", "CC BY-SA 4.0"),
               _r(T + "e/e2/Delegate_from_Chaganian_in_the_Afrasiab_murals_650_CE.jpg/960px-Delegate_from_Chaganian_in_the_Afrasiab_murals_650_CE.jpg", "Delegate_from_Chaganian_in_the_Afrasiab_murals_650_CE.jpg", "Chag‘oniyon elchisi tasviri", "noma’lum", "jamoat mulki"),
               _r(T + "c/ca/Afrasiab_Sogdian_inscription.jpg/960px-Afrasiab_Sogdian_inscription.jpg", "Afrasiab_Sogdian_inscription.jpg", "Sug‘dcha yozuv", "Northeast Asian History Foundation", "jamoat mulki")],
         savol="VII asrda Samarqand qaysi mamlakatlar bilan aloqa qilgan?",
         gipoteza="Samarqand xalqaro diplomatiya markazi bo‘lgan.",
         dalil=["To‘rt devorli, 11 × 11 metrli zal suratlari. 1965-yilda yo‘l ishlari paytida tasodifan topilgan.",
                "G‘arbiy devorda sovg‘a keltirgan elchilar tasviri.",
                "Chag‘oniyon elchisi kiyimiga yozilgan, 16 ta qisqa satrdan iborat sug‘dcha matn (inv. KP-6251). Unda hukmdor Varxuman tilga olinadi."],
         manba="Elchi tasviri va undagi yozuv",
         javob=["Ismi noma’lum sug‘d rassomlari va xattoti.",
                "Zodagonlar uyi yoki saroyning qabul zalini bezash va hukmdor nufuzini ko‘rsatish uchun.",
                "Qabulga kelgan mehmonlar uchun.",
                "Varxuman davrida Samarqandda chet el elchilari mavzusi muhim bo‘lganiga, Chag‘oniyon bilan aloqaga.",
                "Tasvirdagi hamma elchi haqiqatan bir kunda kelganiga. Surat hukmdorni ulug‘lash uchun chizilgan bo‘lishi mumkin."],
         qiyos="Xitoy manbalariga ko‘ra, imperator Gaozun 650–655-yillarda Varxumanni Samarqand hukmdori deb tan olgan. Tasvir, sug‘dcha yozuv va Xitoy yilnomasi bir hukmdorni ko‘rsatadi.",
         xulosa="Taxmin kuchli dalilga ega: uch mustaqil manba bir-birini tasdiqlaydi. Ammo elchilar soni va qabul sahnasi aynan shunday bo‘lgani isbotlanmagan.",
         tekshir="Boshqa elchilar qaysi mamlakatdan ekanini tadqiqotchilar kiyim va soch shakliga qarab aniqlagan. Yozuvi bor va yozuvi yo‘q tasvirning ishonch darajasi bir xilmi?",
         empatiya="Elchi begona saroyga kirib bormoqda. U o‘zini qanday tanishtiradi, nimadan ehtiyot bo‘ladi?",
         dars="6–7-sinf, 15 daqiqa. O‘quvchi elchi tasviridan uch belgi topadi: kiyim, sovg‘a, yozuv. Har bir belgidan bitta xulosa va bitta savol yozadi.",
         manbalar=[("Samarqand davlat muzey-qo‘riqxonasi: sug‘diy yozuvlari", "https://samarkandmuseum.uz/uz/muzey-kolleksiyalari/sugdiy-yozuvlari"),
                   ("Afrosiyobdagi “Elchilar zali”, society.uz", "https://society.uz/uz/news/detail/news/2636"),
                   ("Luvrdagi ko‘rgazma: “Elchilar zali”, gazeta.uz, 24.11.2022", "https://www.gazeta.uz/oz/2022/11/24/louvre-museum/")]),
    dict(slug="fayoztepa", nom="O‘zbekiston tarixi davlat muzeyi", joy="Toshkent shahri",
         mavzu="Kushon davri: buddaviylik va Ipak yo‘li", davr="I–II asrlar", eksponat="Fayoztepadan topilgan Budda va ikki rohib haykali",
         rasm=[_r(T + "e/e2/Termez_Fayaz_Tepe_Complex_1st-3rd_cent_CE_Buddha_with_Monks_2nd_cent_CE.jpg/960px-Termez_Fayaz_Tepe_Complex_1st-3rd_cent_CE_Buddha_with_Monks_2nd_cent_CE.jpg", "Termez_Fayaz_Tepe_Complex_1st-3rd_cent_CE_Buddha_with_Monks_2nd_cent_CE.jpg", "Budda va rohiblar, asl nusxa", "Bruce Allardice", "CC BY-SA 2.0")],
         savol="Bitta haykal qadimgi Termizda buddaviylik keng yoyilganini isbotlaydimi?",
         gipoteza="Termiz buddaviylik markazlaridan biri bo‘lgan.",
         dalil=["Bodxi daraxti ostida o‘tirgan Budda va ikki yonida rohiblar tasvirlangan ohaktosh haykal.",
                "Kompozitsiya korinf uslubidagi ustunlar bilan hoshiyalangan, ya’ni unda yunon-rim ta’siri bor.",
                "Haykal topilgan Fayoztepa majmuasida ibodatxona, monastir va xo‘jalik qismi ochilgan."],
         manba="Budda va rohiblar haykali",
         javob=["Ismi noma’lum haykaltarosh. Kushon davri ustaxonasi.",
                "Ibodatxonani bezash va sajda uchun.",
                "Rohiblar va ziyoratchilar uchun.",
                "Termizda buddaviy ibodatxona bo‘lganiga va mahalliy san’atda hind hamda ellinistik uslub uchrashganiga.",
                "Aholining qancha qismi buddaviy bo‘lganiga. Bitta haykaldan butun shahar dinini aniqlab bo‘lmaydi."],
         qiyos="Topilish tarixi manbalarda ikki xil. Birida haykalni 1968-yil bahorida cho‘pon Absad Beknayev topgani, boshqasida arxeolog Lazar Albaum aniqlagani yozilgan. Yodgorlikni 1968–1976-yillarda Albaum o‘rgangan. Demak, ikki manba bir voqeaning ikki bosqichini aytayotgan bo‘lishi mumkin.",
         xulosa="Haykalning o‘zi yetarli emas. Uni ibodatxona, monastir va qo‘shni Qoratepa yodgorligi bilan birga olsak, Termiz muhim buddaviylik markazi bo‘lgani asosli xulosa bo‘ladi.",
         tekshir="Asl nusxa Toshkentda, Termiz arxeologiya muzeyida esa uning nusxasi turadi. Talaba yorliqdan “asl” yoki “nusxa” ekanini tekshirishi shart.",
         empatiya="Uzoq yo‘ldan kelgan ziyoratchi bu haykal oldida nimani his qilgan bo‘lishi mumkin? Javobni dalil bilan cheklang.",
         dars="6-sinf, 15 daqiqa. O‘quvchi haykaldan ikki madaniyat belgisini topadi: hind va yunon. Keyin xaritada Termizni belgilab, sababini tushuntiradi.",
         manbalar=[("Luvrdagi ko‘rgazma: Fayoztepa haykali, gazeta.uz, 24.11.2022", "https://www.gazeta.uz/oz/2022/11/24/louvre-museum/"),
                   ("Fayoztepa majmuasi: asl nusxa va nusxa haqida", "https://uzbekistan.travel/uz/o/fayoztepa-buddaviylik-ibodatxonasi-majmuasi/"),
                   ("Fayoztepa majmuasi, meros.uz (cho‘pon Beknayev haqida)", "https://meros.uz/object/fayoztepa-majmuasi")]),
    dict(slug="ulugbek", nom="Ulug‘bek rasadxonasi muzeyi", joy="Samarqand shahri, Afrosiyob yaqini",
         mavzu="Temuriylar davri: ilm-fan", davr="XV asr", eksponat="Ulkan burchak o‘lchagich (sekstant) qoldig‘i",
         rasm=[_r(T + "6/62/Observatie_Ulugbek_sextant.JPG/960px-Observatie_Ulugbek_sextant.JPG", "Observatie_Ulugbek_sextant.JPG", "Asbobning yer ostidagi qismi", "Bobyrr", "CC BY-SA 4.0"),
               _r(T + "f/fe/Cross-sectional_Model_of_the_Ulugh_Beg_Observatory_and_its_Great_Sextant.jpg/960px-Cross-sectional_Model_of_the_Ulugh_Beg_Observatory_and_its_Great_Sextant.jpg", "Cross-sectional_Model_of_the_Ulugh_Beg_Observatory_and_its_Great_Sextant.jpg", "Rasadxona maketi (zamonaviy qayta tiklash)", "Abdullayev uz", "CC BY-SA 4.0"),
               _r(T + "4/43/Ulugh_Beg_observatory.JPG/960px-Ulugh_Beg_observatory.JPG", "Ulugh_Beg_observatory.JPG", "Yodgorlikning bugungi ko‘rinishi", "Alaexis", "CC BY-SA 2.5")],
         savol="Teleskop bo‘lmagan davrda yulduzlar o‘rni qanday aniq o‘lchangan?",
         gipoteza="Aniqlikka asbobni juda katta qurish orqali erishilgan.",
         dalil=["Yer ostida saqlangan yoy qoldig‘i, balandligi 11 metrga yaqin.",
                "Asbob radiusi 40,2 metr deb hisoblangan.",
                "“Ziji jadidi Ko‘ragoniy” jadvali: 1018 ta yulduz, 1437-yil atrofida yakunlangan."],
         manba="Sekstant qoldig‘i",
         javob=["Ulug‘bek rahbarligida ustalar va olimlar: G‘iyosiddin Koshiy, Qozizoda Rumiy, Ali Qushchi.",
                "Osmon jismlarining ufqdan balandligini o‘lchash uchun.",
                "Rasadxona olimlari uchun.",
                "XV asr Samarqandida yirik ilmiy asbob qurilgani va o‘lchov olib borilganiga.",
                "Binoning yuqori qismi qanday ko‘rinishda bo‘lganiga. U saqlanmagan, shuning uchun maket taxminga ham tayanadi."],
         qiyos="Asbob qoldig‘ini “Zij” jadvali bilan solishtirish kerak. Biri o‘lchash vositasini, ikkinchisi o‘lchash natijasini ko‘rsatadi.",
         xulosa="Taxmin asosli: asbob qoldig‘i va yozma jadval bir-birini to‘ldiradi. Lekin maketni asl manba deb olish mumkin emas.",
         tekshir="Ayrim manbalar asbobni sekstant, ayrimlari kvadrant deb ataydi. Bu farq nimaga bog‘liqligini tekshiring.",
         empatiya="1908-yilda V.L. Vyatkin qoldiqlarni Abu Sa’id Maxzum yordamida topgan. Nega ko‘p matnda bitta ism aytiladi? Unutilgan ishtirokchini qanday tiklaymiz?",
         dars="7-sinf, 15 daqiqa. O‘quvchi uch rasmdan qaysi biri asl qoldiq, qaysi biri qayta tiklash ekanini ajratadi va isbotlaydi.",
         manbalar=[("Samarqand davlat tibbiyot universiteti: Samarqand tarixi", "https://www.sammu.uz/uz/pages/about_samarkand"),
                   ("Ulug‘bek rasadxonasi, Vikipediya", "https://uz.wikipedia.org/wiki/Ulug%CA%BBbek_rasadxonasi"),
                   ("Samarqandda 1018 ta yulduz qanday sanalgan?", "https://odam.uz/ulug%CA%BBbek-rasadxonasi-samarqandda-1018-ta-yulduz-qanday-sanalgan/")]),
]
MISOL = {m["slug"]: m for m in _M}


def register_misollar(app):
    @app.route("/misollar")
    def misollar():
        return render_template("misollar.html", misol=_M)

    @app.route("/misollar/<slug>")
    def misol(slug):
        m = MISOL.get(slug)
        if m is None:
            abort(404)
        i = _M.index(m)
        return render_template("misol.html", m=m, savollar=SAVOLLAR, keyingi=_M[(i + 1) % len(_M)])
