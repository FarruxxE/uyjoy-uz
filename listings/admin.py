from django.contrib import admin

from .models import Article, Favorite, Listing, ListingImage, PropertyType, Region


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'latitude', 'longitude', 'listing_count')
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description="E'lonlar soni")
    def listing_count(self, obj):
        return obj.listings.count()


@admin.register(PropertyType)
class PropertyTypeAdmin(admin.ModelAdmin):
    list_display = ('icon', 'name', 'slug', 'listing_count')
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description="E'lonlar soni")
    def listing_count(self, obj):
        return obj.listings.count()


class ListingImageInline(admin.TabularInline):
    model = ListingImage
    extra = 1


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'deal_type', 'property_type', 'region', 'price', 'currency', 'status', 'is_featured', 'owner', 'created_at')
    list_filter = ('status', 'deal_type', 'property_type', 'region', 'is_featured')
    search_fields = ('title', 'description', 'owner__username', 'district', 'address')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('status', 'is_featured')
    date_hierarchy = 'created_at'
    inlines = [ListingImageInline]
    actions = ['approve_listings', 'reject_listings']

    @admin.action(description="Tanlangan e'lonlarni tasdiqlash")
    def approve_listings(self, request, queryset):
        queryset.update(status=Listing.STATUS_APPROVED)

    @admin.action(description="Tanlangan e'lonlarni rad etish")
    def reject_listings(self, request, queryset):
        queryset.update(status=Listing.STATUS_REJECTED)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'listing', 'created_at')
    search_fields = ('user__username', 'listing__title')


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('icon', 'title', 'is_published', 'created_at')
    list_filter = ('is_published',)
    list_editable = ('is_published',)
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'excerpt', 'content')
