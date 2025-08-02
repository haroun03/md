# extractor_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('extract_link', views.extract_link_get, name='extract_link_get'),
    path('get_link', views.extract_link_post, name='extract_link_post'),
]