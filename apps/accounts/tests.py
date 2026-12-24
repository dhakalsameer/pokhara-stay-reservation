
from django.test import TestCase
from django.urls import reverse

from .models import User


class CustomerRegistrationTests(TestCase):

    def setUp(self):
        self.register_url = reverse("register")

        self.valid_data = {
            "username": "newcustomer",
            "email": "customer@example.com",
            "phone_number": "9800000000",
            "password1": "StrongPass!9284",
            "password2": "StrongPass!9284",
        }

    def test_registration_page_loads(self):
        response = self.client.get(self.register_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/register.html")

    def test_customer_can_register_successfully(self):
        response = self.client.post(
            self.register_url,
            self.valid_data,
        )

        user = User.objects.get(username="newcustomer")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertTrue(user.check_password("StrongPass!9284"))
        self.assertNotEqual(user.password, "StrongPass!9284")
        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            user.pk,
        )

    def test_customer_cannot_choose_owner_role(self):
        data = self.valid_data.copy()
        data["role"] = User.Role.OWNER

        self.client.post(self.register_url, data)

        user = User.objects.get(username="newcustomer")

        self.assertEqual(user.role, User.Role.CUSTOMER)

    def test_registration_rejects_mismatched_passwords(self):
        data = self.valid_data.copy()
        data["password2"] = "DifferentPass!123"

        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="newcustomer").exists()
        )

