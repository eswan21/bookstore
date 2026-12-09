from django import forms
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils.crypto import get_random_string
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .emails import send_temporary_password_email
from .forms import EmailSignupForm, email_in_use
from shop.cart_utils import merge_session_cart_to_db

def signup(request):
    form = EmailSignupForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            if not email_in_use(form.cleaned_data["email"]):
                raise
            form.add_error("email", "This email is already registered.")
        else:
            return redirect("home")
    return render(request, "sign_up.html", {"form": form})


def login_destination(request, url, fallback):
    if url and url.startswith("/") and url_has_allowed_host_and_scheme(
        url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return url
    return reverse(fallback)


def log_in(request):
    next_url = request.POST.get("next") if request.method == "POST" else request.GET.get("next")
    next_url = login_destination(request, next_url, "home")
    if request.method == "POST":
        email = (request.POST.get("email") or "").strip().lower()
        password = request.POST.get("password")
        try:
            account = User.objects.get(email__iexact=email) if email else None
        except (User.DoesNotExist, User.MultipleObjectsReturned):
            account = None
        user = authenticate(request, username=account.username if account else "", password=password)
        if user is not None:
            login(request, user)
            merge_session_cart_to_db(request, user)
            return redirect(next_url)

        if request.POST.get("checkout"):
            return render(request, "order/checkout_email.html", {
            "login_error": "Invalid email or password."
        })
        return render(request, "login.html", {
            "error": "Invalid email or password.",
            "next": next_url,
        })
    return render(request, "login.html", {"next": next_url})

@require_POST
def log_out(request):
    logout(request)
    return redirect("home")

def quick_register(request):
    if request.method != "POST":
        return redirect("checkout_email")

    try:
        email = forms.EmailField(max_length=150).clean(request.POST.get("email")).lower()
    except forms.ValidationError:
        return render(request, "order/checkout_email.html", {
            "quick_register_error": "Please enter a valid email."
        })

    if email_in_use(email):
        return render(request, "order/checkout_email.html", {
            "quick_register_error": "This email is already registered. Please log in."
        })

    temp_password = get_random_string(
        length=10,
        allowed_chars="abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    )

    try:
        with transaction.atomic():
            user = User.objects.create_user(username=email, email=email, password=temp_password)
    except IntegrityError:
        if not email_in_use(email):
            raise
        return render(request, "order/checkout_email.html", {
            "quick_register_error": "This email is already registered. Please log in."
        })

    transaction.on_commit(lambda: send_temporary_password_email(user, temp_password))

    login(request, user)
    merge_session_cart_to_db(request, user)

    messages.success(
        request,
        "Account created. We sent a temporary password to your email."
    )
    return redirect(login_destination(request, request.POST.get("next"), "checkout_address"))
