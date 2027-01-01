
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.businesses.models import Business, Membership

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone",
        ]


class RegisterSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150)

    last_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
    )

    email = serializers.EmailField()

    phone = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
    )

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    business_name = serializers.CharField(max_length=200)

    business_type = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )

    def validate_email(self, value):
        value = value.strip().lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    @transaction.atomic
    def create(self, validated_data):
        data = validated_data.copy()

        business_name = data.pop("business_name")
        business_type = data.pop("business_type", "")
        password = data.pop("password")

        user = User.objects.create_user(
            password=password,
            **data,
        )

        business = Business.objects.create(
            name=business_name,
            business_type=business_type,
        )

        Membership.objects.create(
            user=user,
            business=business,
            role=Membership.Role.OWNER,
        )

        return user

    def to_representation(self, instance):
        return UserSerializer(
            instance,
            context=self.context,
        ).data


class EmailTokenSerializer(TokenObtainPairSerializer):
    username_field = User.EMAIL_FIELD

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        return token
