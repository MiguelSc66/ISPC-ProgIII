from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from django.contrib.auth.models import User
from .models import UserProfile, OTP


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    email = serializers.EmailField(
        validators=[
            UniqueValidator(
                queryset=User.objects.all(), message='Ya existe un usuario con este email.'
            )
        ]
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = UserProfile
        fields = ['user', 'encrypted_info', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class OTPRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("No existe un usuario con este correo.")
        return value


class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)

    def validate(self, data):
        email = data.get('email')
        code = data.get('code')
        try:
            user = User.objects.get(email=email)
            otp = user.otps.filter(code=code, is_verified=False).latest('created_at')
            if otp.is_expired():
                raise serializers.ValidationError("El código OTP ha expirado.")
        except (User.DoesNotExist, OTP.DoesNotExist):
            raise serializers.ValidationError("Código inválido o correo no encontrado.")
        return data


class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, data):
        email = data.get('email')
        code = data.get('code')
        try:
            user = User.objects.get(email=email)
            otp = user.otps.filter(code=code, is_verified=True).latest('created_at')
            if otp.is_expired():
                raise serializers.ValidationError("El código OTP ha expirado.")
        except (User.DoesNotExist, OTP.DoesNotExist):
            raise serializers.ValidationError("No se ha verificado el código para este correo.")
        return data