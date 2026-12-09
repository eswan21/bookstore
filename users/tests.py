from urllib.parse import urlsplit

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse


class EmailLoginTests(TestCase):
    def test_signup_saves_email_for_login_and_recovery(self):
        email = "reader@example.com"
        password = "New-bookstore-passphrase!"
        response = self.client.post(reverse("signup"), {
            "email": email.upper(),
            "password1": password,
            "password2": password,
        })
        self.assertRedirects(response, reverse("home"))
        user = User.objects.get(email=email)

        response = self.client.post(reverse("login"), {"email": email, "password": password})

        self.assertRedirects(response, reverse("home"))
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))

    def test_checkout_login_accepts_existing_account_with_a_different_username(self):
        password = "Old-bookstore-passphrase!"
        user = User.objects.create_user(
            username="legacy-reader", email="reader@example.com", password=password
        )
        response = self.client.post(reverse("login"), {
            "email": user.email.upper(), "password": password,
            "checkout": "1", "next": reverse("cart"),
        })

        self.assertRedirects(response, reverse("cart"))
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))


class PasswordResetTests(TestCase):
    def test_reset_link_can_change_password_once(self):
        user = User.objects.create_user(
            username="reader",
            email="reader@example.com",
            password="Old-bookstore-passphrase!",
        )
        response = self.client.post(reverse("password_reset"), {"email": user.email})
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])
        link = next(line for line in mail.outbox[0].body.splitlines() if line.startswith("http"))
        path = urlsplit(link).path

        response = self.client.get(path, follow=True)
        self.assertTrue(response.context["validlink"])
        form_path = response.redirect_chain[-1][0]
        new_password = "New-bookstore-passphrase!"
        response = self.client.post(form_path, {
            "new_password1": new_password,
            "new_password2": new_password,
        })
        self.assertRedirects(response, reverse("password_reset_complete"))
        user.refresh_from_db()
        self.assertTrue(user.check_password(new_password))
        self.assertFalse(self.client.get(path).context["validlink"])

    def test_unknown_email_shows_same_confirmation_without_sending_mail(self):
        response = self.client.post(reverse("password_reset"), {"email": "unknown@example.com"})

        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)
