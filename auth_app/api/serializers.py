"""Serializers for registration, authentication, and user summaries."""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate

User = get_user_model()


class RegistrationSerializer(serializers.ModelSerializer):
    """Validate registration data and create a user with a hashed password."""

    fullname = serializers.CharField(max_length=150)
    repeated_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["fullname", "email", "password", "repeated_password"]
        extra_kwargs = {
            "password": {"write_only": True},
            "email": {"required": True},
        }

    def validate_email(self, value):
        """Reject email addresses already used by another account."""
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate(self, data):
        """Ensure both password values match and meet Django's password rules."""
        if data["password"] != data["repeated_password"]:
            raise serializers.ValidationError(
                {"repeated_password": "Password does not match."}
            )
        validate_password(data["password"])
        return data

    def create(self, validated_data):
        """Create a user after removing the confirmation-only password field."""
        validated_data.pop("repeated_password")
        fullname = validated_data.pop("fullname")

        user = User(
            email=validated_data["email"],
            fullname=fullname,
        )
        user.set_password(validated_data["password"])
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    """Validate email and password credentials against Django authentication."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate(self, data):
        """Authenticate submitted credentials and expose the signed-in user."""
        user = authenticate(
            request=self.context.get("request"),
            email=data["email"],
            password=data["password"],
        )

        if not user:
            raise serializers.ValidationError("Invalid email or password.")

        data["user"] = user
        return data


class UserShortSerializer(serializers.ModelSerializer):
    """Expose public fields that identify a user in API responses."""
    class Meta:
        model = User
        fields = ["id", "email", "fullname"]
