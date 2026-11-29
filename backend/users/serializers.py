from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from .models import CustomUser


# ─────────────────────────────────────────
# REGISTER
# ─────────────────────────────────────────

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'},
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        label='Confirm Password',
        style={'input_type': 'password'},
    )

    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'email',
            'password',
            'password2',
            'role',
        ]
        extra_kwargs = {
            'first_name': {'required': True, 'min_length': 2},
            'last_name':  {'required': True, 'min_length': 2},
            'email':      {'required': True},
            'role':       {'required': True},
        }

    def validate_email(self, value):
        email = value.lower().strip()
        if CustomUser.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                'An account with this email already exists.'
            )
        return email

    def validate_role(self, value):
        allowed = ['job_seeker', 'employer']
        if value not in allowed:
            raise serializers.ValidationError(
                f'Role must be one of: {", ".join(allowed)}'
            )
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {'password': 'Passwords do not match.'}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')

        # Generate unique username from email
        email = validated_data['email']
        base_username = email.split('@')[0].lower()
        username = base_username
        counter = 1
        while CustomUser.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        user = CustomUser.objects.create_user(
            username=username,
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['first_name'].strip(),
            last_name=validated_data['last_name'].strip(),
            role=validated_data['role'],
            is_email_verified=False,  # Requires email verification
        )
        return user


# ─────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
    )


# ─────────────────────────────────────────
# USER PROFILE
# ─────────────────────────────────────────

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = CustomUser
        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'full_name',
            'role',
            'phone',
            'location',
            'linkedin_url',
            'summary',
            'profile_photo',
            'is_email_verified',
            'is_active',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'email',
            'role',
            'is_email_verified',
            'is_active',
            'created_at',
        ]


# ─────────────────────────────────────────
# PROFILE UPDATE
# ─────────────────────────────────────────

class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'phone',
            'location',
            'linkedin_url',
            'summary',
            'profile_photo',
        ]
        extra_kwargs = {
            'first_name': {'min_length': 2},
            'last_name':  {'min_length': 2},
        }


# ─────────────────────────────────────────
# CHANGE PASSWORD
# ─────────────────────────────────────────

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'},
    )
    new_password2 = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
    )

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError(
                {'new_password': 'New passwords do not match.'}
            )
        return attrs


# ─────────────────────────────────────────
# PASSWORD RESET
# ─────────────────────────────────────────

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'},
    )
    new_password2 = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
    )

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError(
                {'new_password': 'Passwords do not match.'}
            )
        return attrs