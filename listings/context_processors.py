from .models import PropertyType, Region
from .translations import LANGUAGES, get_translations


def nav_data(request):
    return {
        'nav_regions': Region.objects.all(),
        'nav_property_types': PropertyType.objects.all(),
    }


def language(request):
    lang = request.COOKIES.get('lang', 'uz')
    return {
        't': get_translations(lang),
        'current_lang': lang,
        'languages': LANGUAGES,
    }
