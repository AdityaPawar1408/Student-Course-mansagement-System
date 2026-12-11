from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserManagerTests(TestCase):
    """Test user creation, validation, and privilege management."""

    PASSWORD = "TestOnlySecure@2026!"

    def test_01_create_user_without_email(self):
        with self.assertRaisesMessage(
            ValueError,
            "An email address is required.",
        ):
            User.objects.create_user(
                email=None,
                password=self.PASSWORD,
            )

    def test_02_create_user_with_blank_email(self):
        for email in ("", "   "):
            with (
                self.subTest(email=email),
                self.assertRaisesMessage(
                    ValueError,
                    "An email address is required.",
                ),
            ):
                User.objects.create_user(
                    email=email,
                    password=self.PASSWORD,
                )

    def test_03_email_normalization(self):
        user = User.objects.create_user(
            email="  Student@EXAMPLE.COM  ",
            password=self.PASSWORD,
        )

        user.refresh_from_db()

        self.assertEqual(user.email, "student@example.com")

    def test_04_default_student_role_and_permissions(self):
        user = User.objects.create_user(
            email="student@example.com",
            password=self.PASSWORD,
        )

        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertTrue(user.is_student)
        self.assertFalse(user.is_admin)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.is_active)

    def test_05_password_is_securely_hashed(self):
        user = User.objects.create_user(
            email="hashed@example.com",
            password=self.PASSWORD,
        )

        user.refresh_from_db()

        self.assertNotEqual(user.password, self.PASSWORD)
        self.assertTrue(user.check_password(self.PASSWORD))
        self.assertFalse(user.check_password("IncorrectPassword"))

    def test_06_create_valid_superuser(self):
        user = User.objects.create_superuser(
            email="admin@example.com",
            password=self.PASSWORD,
        )

        user.refresh_from_db()

        self.assertEqual(user.role, User.Role.ADMIN)
        self.assertTrue(user.is_admin)
        self.assertFalse(user.is_student)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password(self.PASSWORD))

    def test_07_superuser_requires_staff_status(self):
        with self.assertRaisesMessage(
            ValueError,
            "Superuser must have is_staff=True.",
        ):
            User.objects.create_superuser(
                email="invalid-staff@example.com",
                password=self.PASSWORD,
                is_staff=False,
            )

        self.assertFalse(
            User.objects.filter(email="invalid-staff@example.com").exists()
        )

    def test_08_superuser_requires_superuser_privilege(self):
        with self.assertRaisesMessage(
            ValueError,
            "Superuser must have is_superuser=True.",
        ):
            User.objects.create_superuser(
                email="invalid-privilege@example.com",
                password=self.PASSWORD,
                is_superuser=False,
            )

        self.assertFalse(
            User.objects.filter(email="invalid-privilege@example.com").exists()
        )

    def test_09_superuser_requires_admin_role(self):
        with self.assertRaisesMessage(
            ValueError,
            "Superuser must have the ADMIN role.",
        ):
            User.objects.create_superuser(
                email="invalid-role@example.com",
                password=self.PASSWORD,
                role=User.Role.STUDENT,
            )

        self.assertFalse(User.objects.filter(email="invalid-role@example.com").exists())

    def test_10_superuser_requires_password(self):
        for password in (None, ""):
            with (
                self.subTest(password=password),
                self.assertRaisesMessage(
                    ValueError,
                    "Superuser must have a password.",
                ),
            ):
                User.objects.create_superuser(
                    email="no-password-admin@example.com",
                    password=password,
                )

        self.assertFalse(
            User.objects.filter(email="no-password-admin@example.com").exists()
        )

    def test_11_regular_user_without_password(self):
        user = User.objects.create_user(
            email="unusable-password@example.com",
        )

        self.assertFalse(user.has_usable_password())
        self.assertFalse(user.check_password(""))

    def test_12_user_string_representation(self):
        user = User.objects.create_user(
            email="representation@example.com",
            password=self.PASSWORD,
        )

        self.assertEqual(str(user), "representation@example.com")

    def test_13_explicit_inactive_user_creation(self):
        user = User.objects.create_user(
            email="inactive@example.com",
            password=self.PASSWORD,
            is_active=False,
        )

        user.refresh_from_db()

        self.assertFalse(user.is_active)
        self.assertEqual(user.role, User.Role.STUDENT)

    def test_14_user_model_authentication_configuration(self):
        self.assertEqual(User.USERNAME_FIELD, "email")
        self.assertEqual(User.REQUIRED_FIELDS, [])
        self.assertEqual(User._meta.db_table, "users")
        self.assertTrue(User._meta.get_field("email").unique)
        self.assertEqual(User._meta.pk.name, "user_id")
