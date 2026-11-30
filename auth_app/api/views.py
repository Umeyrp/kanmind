from rest_framework.generics import CreateAPIView
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework.authtoken.views import ObtainAuthToken
from .serializers import RegistrationSerializer, LoginSerializer
from auth_app.api.serializers import UserShortSerializer
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

User = get_user_model()


class LoginView(ObtainAuthToken):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, created = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "fullname": user.fullname,
                "email": user.email,
                "user_id": user.pk,
            }
        )


class RegistrationView(CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        token, created = Token.objects.get_or_create(user=user)

        return Response(
            {
                "token": token.key,
                "fullname": user.fullname,
                "email": user.email,
                "user_id": user.id,
            },
            status=status.HTTP_201_CREATED,
        )


class EmailCheckView(APIView):
    def get(self, request):

        email = self.request.query_params.get("email")

        try:
            validate_email(email)
        except ValidationError:
            return Response({}, status=400)

        user = (
            User.objects.filter(email=email).values("id", "email", "fullname").first()
        )

        if not user:
            return Response({}, status=404)

        return Response(user)
