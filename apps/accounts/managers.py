
from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """Custom manager for email-based authentication."""

    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user."""

        if not email or not email.strip():
            raise ValueError("An email address is required.")

        email = self.normalize_email(email.strip()).lower()

        extra_fields.setdefault("role", "STUDENT")
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)

        user = self.model(
            email=email,
            **extra_fields,
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(
        self, email, password=None, **extra_fields
    ):
        """Create and save a superuser."""

        extra_fields.setdefault("role", "ADMIN")
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(
                "Superuser must have is_staff=True."
            )

        if extra_fields.get("is_superuser") is not True:
            raise ValueError(
                "Superuser must have is_superuser=True."
            )

        if extra_fields.get("role") != "ADMIN":
            raise ValueError(
                "Superuser must have the ADMIN role."
            )

        if not password:
            raise ValueError(
                "Superuser must have a password."
            )

        return self.create_user(
            email,
            password,
            **extra_fields,
        )
