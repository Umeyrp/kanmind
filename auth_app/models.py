"""Database models and managers for email-based authentication."""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class CustomUserManager(BaseUserManager):
    """Create users whose unique login identifier is their email address."""

    def create_user(self, email, fullname, password=None, **extra_fields):
        """Create and persist a regular user with a securely hashed password."""
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, fullname=fullname, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, fullname, password=None, **extra_fields):
        """Create and persist a user with administrator privileges."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        return self.create_user(email, fullname, password, **extra_fields)


class CustomUser(AbstractUser):
    """Application user that uses email rather than a username to sign in."""
    username = None
    email = models.EmailField(unique=True)
    fullname = models.CharField(max_length=150)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["fullname"]

    objects = CustomUserManager()

    def __str__(self):
        """Return the email address as the user representation."""
        return self.email
