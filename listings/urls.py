from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'listings'

urlpatterns = [
    path('', views.home, name='home'),
    path('elonlar/', views.listing_list, name='listing_list'),
    path('elonlar/<slug:slug>/', views.listing_detail, name='listing_detail'),
    path('yangi-elon/', views.listing_create, name='listing_create'),
    path('sevimli/<int:listing_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('maslahatlar/', views.article_list, name='article_list'),
    path('maslahatlar/<slug:slug>/', views.article_detail, name='article_detail'),
    path('profil/', views.profile_view, name='profile'),
    path('register/', views.register, name='register'),
    path('login/', views.ListingsLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('set-language/', views.set_language, name='set_language'),
]
