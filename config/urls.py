"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve as serve_static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('listings.urls', namespace='listings')),
    re_path(
        r'^media/(?P<path>.*)$',
        serve_static,
        {'document_root': settings.MEDIA_ROOT},
    ),
]
