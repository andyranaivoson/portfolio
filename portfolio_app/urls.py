from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("a-propos/", views.about, name="about"),
    path("competences/", views.skills, name="skills"),
    path("projets/", views.projects, name="projects"),
    path("projets/<slug:slug>/", views.project_detail, name="project_detail"),
    path("parcours/", views.experience, name="experience"),
    path("contact/", views.contact, name="contact"),
]
