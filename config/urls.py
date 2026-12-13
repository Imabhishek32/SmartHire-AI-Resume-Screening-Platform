from django.contrib import admin
from django.contrib.auth import views as a
from django.urls import path
from core import views as v

def msg(cls, title, text):
    return cls.as_view(template_name="message.html", extra_context={"title": title, "text": text})

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", v.dashboard, name="dashboard"),
    path("register/", v.register, name="register"),
    path("login/", a.LoginView.as_view(template_name="form.html", extra_context={"title": "Log in", "login": True}), name="login"),
    path("logout/", a.LogoutView.as_view(next_page="login"), name="logout"),
    path("reset/", a.PasswordResetView.as_view(template_name="form.html", email_template_name="reset_email.txt", extra_context={"title": "Reset password"}), name="password_reset"),
    path("reset/sent/", msg(a.PasswordResetDoneView, "Check your email", "If that address has an account, a reset link was sent."), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", a.PasswordResetConfirmView.as_view(template_name="form.html", extra_context={"title": "Choose a new password"}), name="password_reset_confirm"),
    path("reset/done/", msg(a.PasswordResetCompleteView, "Password changed", "You can log in now."), name="password_reset_complete"),
    path("jobs/new/", v.job_form, name="job_new"),
    path("jobs/<int:pk>/", v.job_detail, name="job"),
    path("jobs/<int:pk>/edit/", v.job_form, name="job_edit"),
    path("jobs/<int:pk>/delete/", v.job_delete, name="job_delete"),
    path("candidates/<int:pk>/", v.candidate, name="candidate"),
]
