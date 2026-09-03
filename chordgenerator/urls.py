from django.urls import path

from chordgenerator.views import index as viewindex

urlpatterns = [
    path("", viewindex),
]
