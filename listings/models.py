from django.conf import settings
from django.db import models
from django.urls import reverse


class Region(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class PropertyType(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    icon = models.CharField(max_length=10, default='🏠', help_text="Emoji belgi, masalan 🏢")

    class Meta:
        verbose_name_plural = 'Property types'
        ordering = ['name']

    def __str__(self):
        return self.name


class Listing(models.Model):
    DEAL_SALE = 'SALE'
    DEAL_RENT = 'RENT'
    DEAL_CHOICES = [
        (DEAL_SALE, 'Sotiladi'),
        (DEAL_RENT, 'Ijaraga beriladi'),
    ]

    CURRENCY_USD = 'USD'
    CURRENCY_UZS = 'UZS'
    CURRENCY_CHOICES = [
        (CURRENCY_USD, 'USD'),
        (CURRENCY_UZS, "UZS"),
    ]

    STATUS_PENDING = 'PENDING'
    STATUS_APPROVED = 'APPROVED'
    STATUS_REJECTED = 'REJECTED'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Ko’rib chiqilmoqda'),
        (STATUS_APPROVED, 'Tasdiqlangan'),
        (STATUS_REJECTED, 'Rad etilgan'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='listings', on_delete=models.CASCADE)
    property_type = models.ForeignKey(PropertyType, related_name='listings', on_delete=models.CASCADE)
    region = models.ForeignKey(Region, related_name='listings', on_delete=models.CASCADE)
    deal_type = models.CharField(max_length=10, choices=DEAL_CHOICES, default=DEAL_SALE)

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    description = models.TextField(blank=True)

    price = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default=CURRENCY_USD)

    district = models.CharField(max_length=150, blank=True)
    address = models.CharField(max_length=255, blank=True)
    rooms = models.PositiveSmallIntegerField(default=1)
    area_sqm = models.DecimalField(max_digits=8, decimal_places=1)
    floor = models.PositiveSmallIntegerField(null=True, blank=True)
    total_floors = models.PositiveSmallIntegerField(null=True, blank=True)
    contact_phone = models.CharField(max_length=20)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, help_text="Bo'sh qoldirilsa hudud markazi ko'rsatiladi")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('listings:listing_detail', args=[self.slug])

    @property
    def cover_image(self):
        first = self.images.first()
        return first.image if first else None

    @property
    def map_lat(self):
        return self.latitude if self.latitude is not None else self.region.latitude

    @property
    def map_lng(self):
        return self.longitude if self.longitude is not None else self.region.longitude


class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='listings/')
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.listing.title} — rasm {self.order}'


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='favorites', on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, related_name='favorited_by', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'listing')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} ♥ {self.listing}'


class Article(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    icon = models.CharField(max_length=10, default='💡')
    excerpt = models.CharField(max_length=300)
    content = models.TextField()
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('listings:article_detail', args=[self.slug])
