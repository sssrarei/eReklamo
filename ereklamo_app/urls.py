from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),

    path("complaint/submit/", views.submit_complaint_view, name="complaint_submit"),
    path("suggestion/submit/", views.submit_suggestion_view, name="suggestion_submit"),


     path("about/", views.about_view, name="about"),
    path("faq/", views.faq_view, name="faq"),
]
