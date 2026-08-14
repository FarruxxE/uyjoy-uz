from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.template.defaultfilters import slugify
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import ListingForm, LoginForm, RegisterForm
from .models import Article, Favorite, Listing, ListingImage, PropertyType, Region
from .translations import LANGUAGES, get_translations


def current_translations(request):
    return get_translations(request.COOKIES.get('lang', 'uz'))


def set_language(request):
    lang = request.GET.get('lang')
    referer = request.META.get('HTTP_REFERER')
    if referer and url_has_allowed_host_and_scheme(referer, allowed_hosts={request.get_host()}):
        response = HttpResponseRedirect(referer)
    else:
        response = redirect(reverse('listings:home'))
    if lang in {code for code, _, _ in LANGUAGES}:
        response.set_cookie('lang', lang, max_age=60 * 60 * 24 * 365)
    return response


def home(request):
    featured = Listing.objects.filter(status=Listing.STATUS_APPROVED, is_featured=True).select_related('property_type', 'region')[:6]
    latest = Listing.objects.filter(status=Listing.STATUS_APPROVED).select_related('property_type', 'region')[:6]

    context = {
        'featured_listings': featured,
        'latest_listings': latest,
        'regions': Region.objects.all(),
        'property_types': PropertyType.objects.all(),
        'total_listings': Listing.objects.filter(status=Listing.STATUS_APPROVED).count(),
        'total_regions': Region.objects.count(),
        'articles': Article.objects.filter(is_published=True)[:3],
    }
    return render(request, 'listings/home.html', context)


def article_list(request):
    articles = Article.objects.filter(is_published=True)
    return render(request, 'listings/article_list.html', {'articles': articles})


def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, is_published=True)
    other_articles = Article.objects.filter(is_published=True).exclude(pk=article.pk)[:3]
    return render(request, 'listings/article_detail.html', {'article': article, 'other_articles': other_articles})


def listing_list(request):
    qs = Listing.objects.filter(status=Listing.STATUS_APPROVED).select_related('property_type', 'region')

    q = request.GET.get('q', '').strip()
    region_slug = request.GET.get('region')
    property_type_slug = request.GET.get('type')
    deal_type = request.GET.get('deal')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    rooms = request.GET.get('rooms')

    active_region = None
    active_property_type = None

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(district__icontains=q) | Q(address__icontains=q))
    if region_slug:
        active_region = get_object_or_404(Region, slug=region_slug)
        qs = qs.filter(region=active_region)
    if property_type_slug:
        active_property_type = get_object_or_404(PropertyType, slug=property_type_slug)
        qs = qs.filter(property_type=active_property_type)
    if deal_type in (Listing.DEAL_SALE, Listing.DEAL_RENT):
        qs = qs.filter(deal_type=deal_type)
    if min_price:
        try:
            qs = qs.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if rooms:
        try:
            qs = qs.filter(rooms__gte=int(rooms))
        except ValueError:
            pass

    context = {
        'listings': qs,
        'regions': Region.objects.all(),
        'property_types': PropertyType.objects.all(),
        'active_region': active_region,
        'active_property_type': active_property_type,
        'deal_type': deal_type,
        'q': q,
        'min_price': min_price or '',
        'max_price': max_price or '',
        'rooms': rooms or '',
    }
    return render(request, 'listings/listing_list.html', context)


def listing_detail(request, slug):
    listing = get_object_or_404(Listing.objects.select_related('property_type', 'region', 'owner'), slug=slug)
    t = current_translations(request)

    if listing.status != Listing.STATUS_APPROVED and listing.owner != request.user and not request.user.is_staff:
        messages.error(request, t['msg_not_approved'])
        return redirect('listings:listing_list')

    if request.user.is_authenticated and listing.owner != request.user:
        Listing.objects.filter(pk=listing.pk).update(views_count=listing.views_count + 1)

    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = Favorite.objects.filter(user=request.user, listing=listing).exists()

    similar = Listing.objects.filter(
        status=Listing.STATUS_APPROVED, region=listing.region
    ).exclude(pk=listing.pk).select_related('property_type', 'region')[:3]

    context = {
        'listing': listing,
        'is_favorited': is_favorited,
        'similar_listings': similar,
    }
    return render(request, 'listings/listing_detail.html', context)


@login_required
def listing_create(request):
    t = current_translations(request)
    if request.method == 'POST':
        form = ListingForm(request.POST)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            base_slug = slugify(form.cleaned_data['title'])[:200] or 'elon'
            slug = base_slug
            counter = 1
            while Listing.objects.filter(slug=slug).exists():
                counter += 1
                slug = f'{base_slug}-{counter}'
            listing.slug = slug
            listing.save()

            for i, image in enumerate(request.FILES.getlist('images')[:10]):
                ListingImage.objects.create(listing=listing, image=image, order=i)

            messages.success(request, t['msg_listing_submitted'])
            return redirect('listings:profile')
    else:
        form = ListingForm()
    return render(request, 'listings/listing_form.html', {'form': form})


@login_required
def toggle_favorite(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    t = current_translations(request)
    if request.method == 'POST':
        favorite, created = Favorite.objects.get_or_create(user=request.user, listing=listing)
        if not created:
            favorite.delete()
            messages.success(request, t['msg_favorite_removed'])
        else:
            messages.success(request, t['msg_favorite_added'])

    referer = request.META.get('HTTP_REFERER')
    if referer and url_has_allowed_host_and_scheme(referer, allowed_hosts={request.get_host()}):
        return HttpResponseRedirect(referer)
    return redirect(listing.get_absolute_url())


@login_required
def profile_view(request):
    my_listings = request.user.listings.select_related('property_type', 'region').all()
    favorites = request.user.favorites.select_related('listing', 'listing__property_type', 'listing__region').all()
    return render(request, 'listings/profile.html', {'my_listings': my_listings, 'favorites': favorites})


def register(request):
    if request.user.is_authenticated:
        return redirect('listings:home')

    t = current_translations(request)
    lang = request.COOKIES.get('lang', 'uz')
    if request.method == 'POST':
        form = RegisterForm(request.POST, lang=lang)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"{t['msg_welcome_prefix']} {user.first_name}!")
            return redirect('listings:home')
    else:
        form = RegisterForm(lang=lang)
    return render(request, 'listings/register.html', {'form': form})


class ListingsLoginView(auth_views.LoginView):
    template_name = 'listings/login.html'
    form_class = LoginForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['lang'] = self.request.COOKIES.get('lang', 'uz')
        return kwargs
