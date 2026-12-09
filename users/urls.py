from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("login/", views.log_in, name="login" ),
    path("logout/", views.log_out, name="logout"),
    path("quick_register/", views.quick_register, name="quick_register"),
    path("forgot_password/", RedirectView.as_view(pattern_name="password_reset"), name="forgot_password"),
    path(
        "password_reset/",
        auth_views.PasswordResetView.as_view(
            template_name="forgot_password.html",
            email_template_name="emails/password_reset.txt",
            subject_template_name="emails/password_reset_subject.txt",
        ),
        name="password_reset",
    ),
    path(
        "password_reset/done/",
        auth_views.PasswordResetDoneView.as_view(template_name="password_reset_done.html"),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(template_name="reset_password.html"),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(template_name="password_reset_complete.html"),
        name="password_reset_complete",
    ),
]



# crud

# create (GET new/POST create)
# /books/new, /books

# read (GET index/GET show)
# /books, /books/1

# update (GET edit/PUT update)
# /books/1/edit, /books/1

# DELETE destroy
# /books/1

# почитать про POST/GET разницу? тело запроса что такое
# - create all base models (relations, migrations)
# - base template (template inheritance?)
# - migrate existing pages (use it)
# - create user, auth/registration process




