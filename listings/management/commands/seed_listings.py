from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from listings.models import Article, Listing, PropertyType, Region

REGIONS = [
    {'name': 'Toshkent shahri', 'slug': 'toshkent-shahri', 'lat': '41.299496', 'lng': '69.240073'},
    {'name': 'Toshkent viloyati', 'slug': 'toshkent-viloyati', 'lat': '41.007700', 'lng': '69.578400'},
    {'name': 'Andijon viloyati', 'slug': 'andijon', 'lat': '40.782100', 'lng': '72.344200'},
    {'name': 'Buxoro viloyati', 'slug': 'buxoro', 'lat': '39.774700', 'lng': '64.428600'},
    {'name': "Farg'ona viloyati", 'slug': 'fargona', 'lat': '40.386400', 'lng': '71.786400'},
    {'name': 'Jizzax viloyati', 'slug': 'jizzax', 'lat': '40.115800', 'lng': '67.842200'},
    {'name': 'Namangan viloyati', 'slug': 'namangan', 'lat': '40.998300', 'lng': '71.672600'},
    {'name': 'Navoiy viloyati', 'slug': 'navoiy', 'lat': '40.084400', 'lng': '65.379200'},
    {'name': 'Qashqadaryo viloyati', 'slug': 'qashqadaryo', 'lat': '38.860600', 'lng': '65.789100'},
    {'name': "Qoraqalpog'iston Respublikasi", 'slug': 'qoraqalpogiston', 'lat': '42.453100', 'lng': '59.610300'},
    {'name': 'Samarqand viloyati', 'slug': 'samarqand', 'lat': '39.627000', 'lng': '66.975000'},
    {'name': 'Sirdaryo viloyati', 'slug': 'sirdaryo', 'lat': '40.843800', 'lng': '68.660600'},
    {'name': 'Surxondaryo viloyati', 'slug': 'surxondaryo', 'lat': '37.940100', 'lng': '67.571700'},
    {'name': 'Xorazm viloyati', 'slug': 'xorazm', 'lat': '41.377500', 'lng': '60.361700'},
]

ARTICLES = [
    {
        'title': "Uy sotib olishda e'tibor berilishi kerak bo'lgan 7 ta muhim narsa",
        'slug': 'uy-sotib-olishda-etibor',
        'icon': '🏠',
        'excerpt': "Birinchi uyingizni sotib olishdan oldin albatta tekshirib chiqing.",
        'content': "1. Hujjatlarning tozaligini tekshiring.\n2. Uy joylashgan hududning infratuzilmasini o'rganing.\n3. Kommunal to'lovlar qarzdorligini so'rang.\n4. Qurilish sifatini mutaxassis bilan ko'zdan kechiring.\n5. Qo'shnilar bilan suhbatlashing.\n6. Narxni bozor bilan solishtiring.\n7. Shartnomani diqqat bilan o'qing.",
    },
    {
        'title': "Kvartira ijaraga berishda narxni qanday belgilash kerak",
        'slug': 'ijara-narxini-belgilash',
        'icon': '💰',
        'excerpt': "To'g'ri narx tez va ishonchli ijarachi topishning kaliti.",
        'content': "Ijara narxini belgilashda hududdagi o'xshash uylarning narxini tahlil qiling, uy holati va jihozlanganligini hisobga oling. Juda yuqori narx uylashning uzoq bo'sh turishiga olib kelishi mumkin.",
    },
    {
        'title': "Ko'chmas mulk bozorida 2026-yil tendentsiyalari",
        'slug': '2026-bozor-tendentsiyalari',
        'icon': '📈',
        'excerpt': "Yangi yilda narxlar va talab qanday o'zgarmoqda?",
        'content': "So'nggi yillarda Toshkent va yirik viloyat markazlarida ko'p qavatli zamonaviy turar-joy majmualariga talab oshib bormoqda. Ayni paytda, ekologik toza hududlardagi hovlilarga ham qiziqish kuchaymoqda.",
    },
    {
        'title': "E'lon rasmlarini qanday chiroyli qilib olish mumkin",
        'slug': 'elon-rasmlari-maslahat',
        'icon': '📸',
        'excerpt': "Sifatli rasmlar e'loningizni 3 barobar tezroq sotadi.",
        'content': "Kunduzi tabiiy yorug'likda suratga oling, xonalarni tartibga solib qo'ying, keng burchakli rakursdan foydalaning va har bir xonadan kamida bitta rasm joylang.",
    },
]

PROPERTY_TYPES = [
    {'name': 'Kvartira', 'slug': 'kvartira', 'icon': '🏢'},
    {'name': "Hovli/uy", 'slug': 'hovli-uy', 'icon': '🏡'},
    {'name': 'Ofis', 'slug': 'ofis', 'icon': '🏬'},
    {'name': 'Yer uchastka', 'slug': 'yer-uchastka', 'icon': '🌳'},
    {'name': 'Tijorat obyekti', 'slug': 'tijorat', 'icon': '🏪'},
]

LISTINGS = [
    {'title': 'Yunusobodda 3 xonali zamonaviy kvartira', 'slug': 'yunusobod-3-xona', 'type': 'kvartira', 'region': 'toshkent-shahri', 'deal': 'SALE', 'price': '78000', 'currency': 'USD', 'district': 'Yunusobod tumani', 'address': 'Amir Temur ko\'chasi', 'rooms': 3, 'area': '82.0', 'floor': 7, 'total_floors': 16, 'featured': True, 'desc': "Yangi ta'mirlangan, mebel bilan, metro yaqin.", 'lat': '41.355900', 'lng': '69.287900'},
    {'title': "Chilonzorda 2 xonali kvartira ijaraga", 'slug': 'chilonzor-2-xona-ijara', 'type': 'kvartira', 'region': 'toshkent-shahri', 'deal': 'RENT', 'price': '450', 'currency': 'USD', 'district': 'Chilonzor tumani', 'address': "Bunyodkor shoh ko'chasi", 'rooms': 2, 'area': '54.0', 'floor': 3, 'total_floors': 9, 'featured': True, 'desc': "To'liq jihozlangan, uzoq muddatga ijaraga beriladi.", 'lat': '41.264600', 'lng': '69.204400'},
    {'title': "Mirzo Ulug'bekda hovli sotiladi", 'slug': 'mirzo-ulugbek-hovli', 'type': 'hovli-uy', 'region': 'toshkent-shahri', 'deal': 'SALE', 'price': '145000', 'currency': 'USD', 'district': "Mirzo Ulug'bek tumani", 'address': 'Qorasuv mahallasi', 'rooms': 5, 'area': '210.0', 'floor': None, 'total_floors': 2, 'featured': True, 'desc': "2 qavatli, hovlisi katta, garaj mavjud.", 'lat': '41.327500', 'lng': '69.322500'},
    {'title': 'Yakkasaroyda ofis xonasi ijaraga', 'slug': 'yakkasaroy-ofis-ijara', 'type': 'ofis', 'region': 'toshkent-shahri', 'deal': 'RENT', 'price': '900', 'currency': 'USD', 'district': 'Yakkasaroy tumani', 'address': "Mustaqillik shoh ko'chasi", 'rooms': 4, 'area': '120.0', 'floor': 2, 'total_floors': 5, 'featured': False, 'desc': "Biznes-markazda, avtoturargoh mavjud.", 'lat': '41.289200', 'lng': '69.240100'},
    {'title': "Sergelida 1 xonali kvartira", 'slug': 'sergeli-1-xona', 'type': 'kvartira', 'region': 'toshkent-shahri', 'deal': 'SALE', 'price': '32000', 'currency': 'USD', 'district': 'Sergeli tumani', 'address': "Qatortol ko'chasi", 'rooms': 1, 'area': '38.0', 'floor': 4, 'total_floors': 9, 'featured': False, 'desc': "Yosh oilalar uchun qulay, yangi uy.", 'lat': '41.208500', 'lng': '69.227300'},
    {'title': "Nurafshonda yer uchastka", 'slug': 'nurafshon-yer-uchastka', 'type': 'yer-uchastka', 'region': 'toshkent-viloyati', 'deal': 'SALE', 'price': '25000', 'currency': 'USD', 'district': 'Nurafshon shahri', 'address': "Bog'bon mahallasi", 'rooms': 0, 'area': '600.0', 'floor': None, 'total_floors': None, 'featured': False, 'desc': "6 sotix, hujjatlari tayyor, qurilishga tayyor.", 'lat': '41.033500', 'lng': '69.348600'},
    {'title': "Angrenda 2 xonali kvartira sotiladi", 'slug': 'angren-2-xona', 'type': 'kvartira', 'region': 'toshkent-viloyati', 'deal': 'SALE', 'price': '29000', 'currency': 'USD', 'district': 'Angren shahri', 'address': "Shahar markazi", 'rooms': 2, 'area': '52.0', 'floor': 2, 'total_floors': 5, 'featured': False, 'desc': "Kon shaharchasi markazida, transport qulay.", 'lat': '41.017700', 'lng': '70.143600'},
    {'title': "Registon yaqinida hovli", 'slug': 'samarqand-registon-hovli', 'type': 'hovli-uy', 'region': 'samarqand', 'deal': 'SALE', 'price': '95000', 'currency': 'USD', 'district': 'Registon ko\'chasi', 'address': 'Markaziy hudud', 'rooms': 4, 'area': '180.0', 'floor': None, 'total_floors': 1, 'featured': True, 'desc': "Tarixiy markazga yaqin, milliy uslubda qurilgan.", 'lat': '39.654700', 'lng': '66.975800'},
    {'title': "Samarqandda 2 xonali kvartira ijaraga", 'slug': 'samarqand-2-xona-ijara', 'type': 'kvartira', 'region': 'samarqand', 'deal': 'RENT', 'price': '250', 'currency': 'USD', 'district': 'Siyob bozori yaqinida', 'address': "Registon ko'chasi", 'rooms': 2, 'area': '50.0', 'floor': 2, 'total_floors': 4, 'featured': False, 'desc': "Talabalar va yosh oilalar uchun qulay narxda.", 'lat': '39.627000', 'lng': '66.975000'},
    {'title': "Samarqandda ofis maydoni", 'slug': 'samarqand-ofis', 'type': 'ofis', 'region': 'samarqand', 'deal': 'RENT', 'price': '500', 'currency': 'USD', 'district': 'Universitet bulvari', 'address': "Universitet bulvari", 'rooms': 3, 'area': '90.0', 'floor': 1, 'total_floors': 4, 'featured': False, 'desc': "Markazda, avtoturargohi bor.", 'lat': '39.647000', 'lng': '66.958000'},
    {'title': "Buxoroda savdo do'koni", 'slug': 'buxoro-tijorat-dokon', 'type': 'tijorat', 'region': 'buxoro', 'deal': 'RENT', 'price': '600', 'currency': 'USD', 'district': 'Markaziy bozor yaqinida', 'address': "Bahouddin Naqshband ko'chasi", 'rooms': 1, 'area': '65.0', 'floor': 1, 'total_floors': 1, 'featured': False, 'desc': "Yo'l bo'yida, mijozlar oqimi baland.", 'lat': '39.774700', 'lng': '64.428600'},
    {'title': "Buxoroda 2 xonali kvartira sotiladi", 'slug': 'buxoro-2-xona', 'type': 'kvartira', 'region': 'buxoro', 'deal': 'SALE', 'price': '36000', 'currency': 'USD', 'district': 'Shahriston tumani', 'address': "Bahouddin Naqshband ko'chasi", 'rooms': 2, 'area': '58.0', 'floor': 3, 'total_floors': 5, 'featured': False, 'desc': "Markazga yaqin, yangi uy.", 'lat': '39.767700', 'lng': '64.421600'},
    {'title': "Farg'onada 3 xonali kvartira", 'slug': 'fargona-3-xona', 'type': 'kvartira', 'region': 'fargona', 'deal': 'SALE', 'price': '48000', 'currency': 'USD', 'district': 'Markaziy tuman', 'address': "Mustaqillik ko'chasi", 'rooms': 3, 'area': '75.0', 'floor': 5, 'total_floors': 5, 'featured': False, 'desc': "Yangi uy, hujjatlar tayyor.", 'lat': '40.386400', 'lng': '71.786400'},
    {'title': "Farg'onada hovli ijaraga", 'slug': 'fargona-hovli-ijara', 'type': 'hovli-uy', 'region': 'fargona', 'deal': 'RENT', 'price': '280', 'currency': 'USD', 'district': 'Marg\'ilon yo\'li', 'address': "Marg'ilon yo'li", 'rooms': 3, 'area': '120.0', 'floor': None, 'total_floors': 1, 'featured': False, 'desc': "Bog'i bilan, oilaviy yashash uchun qulay.", 'lat': '40.379400', 'lng': '71.796400'},
    {'title': "Andijonda hovli ijaraga", 'slug': 'andijon-hovli-ijara', 'type': 'hovli-uy', 'region': 'andijon', 'deal': 'RENT', 'price': '300', 'currency': 'USD', 'district': 'Bog\'ishamol tumani', 'address': "Bobur shoh ko'chasi", 'rooms': 4, 'area': '140.0', 'floor': None, 'total_floors': 1, 'featured': False, 'desc': "Katta hovli, bog'i bilan.", 'lat': '40.782100', 'lng': '72.344200'},
    {'title': "Andijonda 2 xonali kvartira sotiladi", 'slug': 'andijon-2-xona', 'type': 'kvartira', 'region': 'andijon', 'deal': 'SALE', 'price': '34000', 'currency': 'USD', 'district': 'Bobur tumani', 'address': "Bobur shoh ko'chasi", 'rooms': 2, 'area': '56.0', 'floor': 2, 'total_floors': 5, 'featured': False, 'desc': "Markazga yaqin, yangi ta'mirlangan.", 'lat': '40.776100', 'lng': '72.350200'},
    {'title': "Namanganda ofis binosi sotiladi", 'slug': 'namangan-ofis-sotiladi', 'type': 'ofis', 'region': 'namangan', 'deal': 'SALE', 'price': '210000', 'currency': 'USD', 'district': 'Markaziy tuman', 'address': "Do'stlik ko'chasi", 'rooms': 8, 'area': '320.0', 'floor': 1, 'total_floors': 3, 'featured': True, 'desc': "3 qavatli mustaqil bino, biznes uchun ideal.", 'lat': '40.998300', 'lng': '71.672600'},
    {'title': "Namanganda 3 xonali kvartira", 'slug': 'namangan-3-xona', 'type': 'kvartira', 'region': 'namangan', 'deal': 'SALE', 'price': '45000', 'currency': 'USD', 'district': 'Uychi ko\'chasi', 'address': "Uychi ko'chasi", 'rooms': 3, 'area': '78.0', 'floor': 4, 'total_floors': 9, 'featured': False, 'desc': "Yangi qurilgan uyda, hujjatlar tayyor.", 'lat': '41.003300', 'lng': '71.667600'},
    {'title': "Xivada mehmonxona yaqinida uy", 'slug': 'xorazm-xiva-uy', 'type': 'hovli-uy', 'region': 'xorazm', 'deal': 'SALE', 'price': '62000', 'currency': 'USD', 'district': 'Xiva shahri', 'address': 'Ichon-Qala yaqinida', 'rooms': 3, 'area': '110.0', 'floor': None, 'total_floors': 1, 'featured': False, 'desc': "Turistik hududga yaqin, investitsiya uchun qulay.", 'lat': '41.377500', 'lng': '60.361700'},
    {'title': "Urganchda 2 xonali kvartira ijaraga", 'slug': 'urganch-2-xona-ijara', 'type': 'kvartira', 'region': 'xorazm', 'deal': 'RENT', 'price': '200', 'currency': 'USD', 'district': 'Urganch shahri', 'address': "Al-Xorazmiy ko'chasi", 'rooms': 2, 'area': '55.0', 'floor': 3, 'total_floors': 5, 'featured': False, 'desc': "Markazda, barcha qulayliklar bilan.", 'lat': '41.550000', 'lng': '60.631400'},
    {'title': "Jizzaxda 3 xonali kvartira sotiladi", 'slug': 'jizzax-3-xona', 'type': 'kvartira', 'region': 'jizzax', 'deal': 'SALE', 'price': '33000', 'currency': 'USD', 'district': 'Markaziy tuman', 'address': "Sharaf Rashidov ko'chasi", 'rooms': 3, 'area': '70.0', 'floor': 3, 'total_floors': 5, 'featured': False, 'desc': "Shahar markazida, yangi ta'mirlangan.", 'lat': '40.115800', 'lng': '67.842200'},
    {'title': "Jizzaxda hovli ijaraga", 'slug': 'jizzax-hovli-ijara', 'type': 'hovli-uy', 'region': 'jizzax', 'deal': 'RENT', 'price': '220', 'currency': 'USD', 'district': 'Do\'stlik mahallasi', 'address': "Do'stlik mahallasi", 'rooms': 4, 'area': '130.0', 'floor': None, 'total_floors': 1, 'featured': False, 'desc': "Katta hovli, bog'dorchilik uchun joyi bor.", 'lat': '40.109800', 'lng': '67.836200'},
    {'title': "Navoiyda 2 xonali kvartira sotiladi", 'slug': 'navoiy-2-xona', 'type': 'kvartira', 'region': 'navoiy', 'deal': 'SALE', 'price': '31000', 'currency': 'USD', 'district': 'Markaziy tuman', 'address': "Galaba ko'chasi", 'rooms': 2, 'area': '54.0', 'floor': 2, 'total_floors': 5, 'featured': False, 'desc': "Sanoat shahri markazida, qulay narxda.", 'lat': '40.084400', 'lng': '65.379200'},
    {'title': "Navoiyda yer uchastka", 'slug': 'navoiy-yer-uchastka', 'type': 'yer-uchastka', 'region': 'navoiy', 'deal': 'SALE', 'price': '18000', 'currency': 'USD', 'district': 'Karmana tumani', 'address': "Karmana tumani", 'rooms': 0, 'area': '800.0', 'floor': None, 'total_floors': None, 'featured': False, 'desc': "8 sotix, qurilishga tayyor uchastka.", 'lat': '40.130000', 'lng': '65.400000'},
    {'title': "Qarshida hovli sotiladi", 'slug': 'qashqadaryo-qarshi-hovli', 'type': 'hovli-uy', 'region': 'qashqadaryo', 'deal': 'SALE', 'price': '58000', 'currency': 'USD', 'district': 'Qarshi shahri', 'address': "Mustaqillik ko'chasi", 'rooms': 4, 'area': '150.0', 'floor': None, 'total_floors': 1, 'featured': False, 'desc': "Shahar markazida, katta hovli.", 'lat': '38.860600', 'lng': '65.789100'},
    {'title': "Qarshida 2 xonali kvartira ijaraga", 'slug': 'qashqadaryo-qarshi-2-xona', 'type': 'kvartira', 'region': 'qashqadaryo', 'deal': 'RENT', 'price': '180', 'currency': 'USD', 'district': 'Qarshi shahri', 'address': "Nasaf ko'chasi", 'rooms': 2, 'area': '52.0', 'floor': 2, 'total_floors': 4, 'featured': False, 'desc': "Markazga yaqin, qulay joyda.", 'lat': '38.866600', 'lng': '65.795100'},
    {'title': "Nukusda 3 xonali kvartira sotiladi", 'slug': 'qoraqalpogiston-nukus-3-xona', 'type': 'kvartira', 'region': 'qoraqalpogiston', 'deal': 'SALE', 'price': '30000', 'currency': 'USD', 'district': 'Nukus shahri', 'address': "Dostlik ko'chasi", 'rooms': 3, 'area': '68.0', 'floor': 4, 'total_floors': 9, 'featured': False, 'desc': "Markaziy hududda, yangi uy.", 'lat': '42.453100', 'lng': '59.610300'},
    {'title': "Nukusda hovli ijaraga", 'slug': 'qoraqalpogiston-nukus-hovli', 'type': 'hovli-uy', 'region': 'qoraqalpogiston', 'deal': 'RENT', 'price': '190', 'currency': 'USD', 'district': 'Nukus shahri', 'address': "Amir Temur ko'chasi", 'rooms': 3, 'area': '100.0', 'floor': None, 'total_floors': 1, 'featured': False, 'desc': "Oilaviy yashash uchun qulay hovli.", 'lat': '42.459100', 'lng': '59.616300'},
    {'title': "Gulistonda 2 xonali kvartira sotiladi", 'slug': 'sirdaryo-guliston-2-xona', 'type': 'kvartira', 'region': 'sirdaryo', 'deal': 'SALE', 'price': '27000', 'currency': 'USD', 'district': 'Guliston shahri', 'address': "Mustaqillik ko'chasi", 'rooms': 2, 'area': '50.0', 'floor': 2, 'total_floors': 4, 'featured': False, 'desc': "Shahar markazida, qulay narxda.", 'lat': '40.489700', 'lng': '68.784200'},
    {'title': "Gulistonda hovli sotiladi", 'slug': 'sirdaryo-guliston-hovli', 'type': 'hovli-uy', 'region': 'sirdaryo', 'deal': 'SALE', 'price': '42000', 'currency': 'USD', 'district': 'Guliston shahri', 'address': "Bog'bon ko'chasi", 'rooms': 3, 'area': '115.0', 'floor': None, 'total_floors': 1, 'featured': False, 'desc': "Bog'i bilan, tinch hududda.", 'lat': '40.495700', 'lng': '68.790200'},
    {'title': "Termizda 2 xonali kvartira ijaraga", 'slug': 'surxondaryo-termiz-2-xona', 'type': 'kvartira', 'region': 'surxondaryo', 'deal': 'RENT', 'price': '170', 'currency': 'USD', 'district': 'Termiz shahri', 'address': "Alpomish ko'chasi", 'rooms': 2, 'area': '53.0', 'floor': 3, 'total_floors': 5, 'featured': False, 'desc': "Universitet yaqinida, talabalar uchun qulay.", 'lat': '37.224200', 'lng': '67.278300'},
    {'title': "Termizda savdo do'koni ijaraga", 'slug': 'surxondaryo-termiz-tijorat', 'type': 'tijorat', 'region': 'surxondaryo', 'deal': 'RENT', 'price': '450', 'currency': 'USD', 'district': 'Termiz shahri', 'address': "Bozor ko'chasi", 'rooms': 1, 'area': '60.0', 'floor': 1, 'total_floors': 1, 'featured': False, 'desc': "Markaziy bozor yaqinida, mijozlar oqimi yaxshi.", 'lat': '37.230200', 'lng': '67.284300'},
]


class Command(BaseCommand):
    help = "Seed initial regions, property types and demo listings for UYJOY.UZ."

    def handle(self, *args, **options):
        region_objs = {}
        for r in REGIONS:
            obj, _ = Region.objects.get_or_create(
                slug=r['slug'],
                defaults={'name': r['name'], 'latitude': Decimal(r['lat']), 'longitude': Decimal(r['lng'])},
            )
            if obj.latitude is None:
                obj.latitude = Decimal(r['lat'])
                obj.longitude = Decimal(r['lng'])
                obj.save()
            region_objs[r['slug']] = obj

        type_objs = {}
        for t in PROPERTY_TYPES:
            obj, _ = PropertyType.objects.get_or_create(slug=t['slug'], defaults={'name': t['name'], 'icon': t['icon']})
            type_objs[t['slug']] = obj

        demo_owner, _ = User.objects.get_or_create(
            username='uyjoy_demo',
            defaults={'first_name': 'UYJOY.UZ', 'last_name': 'Rieltor', 'email': 'demo@uyjoy.uz'},
        )
        if not demo_owner.has_usable_password():
            demo_owner.set_password('DemoRieltor2026')
            demo_owner.save()

        created = 0
        for item in LISTINGS:
            _, was_created = Listing.objects.get_or_create(
                slug=item['slug'],
                defaults={
                    'owner': demo_owner,
                    'property_type': type_objs[item['type']],
                    'region': region_objs[item['region']],
                    'deal_type': item['deal'],
                    'title': item['title'],
                    'description': item['desc'],
                    'price': Decimal(item['price']),
                    'currency': item['currency'],
                    'district': item['district'],
                    'address': item['address'],
                    'rooms': item['rooms'],
                    'area_sqm': Decimal(item['area']),
                    'floor': item['floor'],
                    'total_floors': item['total_floors'],
                    'contact_phone': '+998 90 123 45 67',
                    'status': Listing.STATUS_APPROVED,
                    'is_featured': item['featured'],
                    'latitude': Decimal(item['lat']) if item.get('lat') else None,
                    'longitude': Decimal(item['lng']) if item.get('lng') else None,
                },
            )
            if was_created:
                created += 1

        articles_created = 0
        for a in ARTICLES:
            _, was_created = Article.objects.get_or_create(
                slug=a['slug'],
                defaults={'title': a['title'], 'icon': a['icon'], 'excerpt': a['excerpt'], 'content': a['content']},
            )
            if was_created:
                articles_created += 1

        self.stdout.write(self.style.SUCCESS(
            'Tayyor: %d hudud, %d mulk turi, %d ta yangi e\'lon, %d ta maqola qo\'shildi.' % (
                len(region_objs), len(type_objs), created, articles_created
            )
        ))
