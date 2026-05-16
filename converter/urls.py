from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('convert/pdf-to-word/', views.convert_pdf_to_word, name='convert_pdf_to_word'),
    path('convert/word-to-pdf/', views.convert_word_to_pdf, name='convert_word_to_pdf'),
]
