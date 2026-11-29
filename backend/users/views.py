from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.views import TokenRefreshView
from django.contrib.auth import authenticate
from rest_framework.decorators import throttle_classes
from rest_framework.throttling import AnonRateThrottle

from .models import CustomUser
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    UpdateProfileSerializer,
    ChangePasswordSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
)
from .utils import (
    send_verification_email,
    send_password_reset_email,
    send_welcome_email,
    verify_verification_token,
    verify_password_reset_token,
)


# ─────────────────────────────────────────
# HELPER: Generate JWT tokens for a user
# ─────────────────────────────────────────

def get_tokens_for_user(user: CustomUser) -> dict:
    """
    Generate access and refresh JWT tokens.
    Adds extra claims: email, role, full_name
    so the frontend doesn't need to call /me/ on every page load.
    """
    refresh = RefreshToken.for_user(user)

    # Embed useful data INTO the token payload
    refresh['email']     = user.email
    refresh['role']      = user.role
    refresh['full_name'] = user.full_name

    return {
        'access':  str(refresh.access_token),
        'refresh': str(refresh),
    }


# ─────────────────────────────────────────
# REGISTER
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """
    POST /api/auth/register/
    Create a new user account (job_seeker or employer).
    Sends a verification email.
    """
    serializer = RegisterSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = serializer.save()

    # Send verification email
    # During dev: prints to terminal (console backend)
    try:
        send_verification_email(user)
        email_sent = True
    except Exception as e:
        print(f"Email send error: {e}")
        email_sent = False

    return Response(
        {
            'message': (
                'Account created successfully. '
                'Please check your email to verify your account.'
            ),
            'email_sent': email_sent,
            'user': {
                'id':    user.pk,
                'email': user.email,
                'role':  user.role,
            },
        },
        status=status.HTTP_201_CREATED,
    )


# ─────────────────────────────────────────
# EMAIL VERIFICATION
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_email_view(request):
    """
    POST /api/auth/verify-email/
    Body: { "token": "<signed token from email link>" }
    Marks user as verified and sends a welcome email.
    """
    token = request.data.get('token', '').strip()

    if not token:
        return Response(
            {'error': 'Verification token is required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user_id = verify_verification_token(token)

    if user_id is None:
        return Response(
            {'error': 'This verification link is invalid or has expired. Please request a new one.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        user = CustomUser.objects.get(pk=user_id)
    except CustomUser.DoesNotExist:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    if user.is_email_verified:
        return Response(
            {'message': 'Your email is already verified. You can log in.'},
            status=status.HTTP_200_OK,
        )

    # Mark as verified
    user.is_email_verified = True
    user.save(update_fields=['is_email_verified'])

    # Send welcome email
    try:
        send_welcome_email(user)
    except Exception:
        pass

    # Return tokens so user is automatically logged in after verification
    tokens = get_tokens_for_user(user)

    return Response(
        {
            'message': 'Email verified successfully! Welcome to SmartMatch.',
            'user':   UserSerializer(user).data,
            'tokens': tokens,
        },
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def resend_verification_view(request):
    """
    POST /api/auth/resend-verification/
    Body: { "email": "user@example.com" }
    Resends the verification email.
    """
    email = request.data.get('email', '').lower().strip()

    if not email:
        return Response(
            {'error': 'Email is required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        user = CustomUser.objects.get(email=email)
    except CustomUser.DoesNotExist:
        # Don't reveal if email exists — security best practice
        return Response(
            {'message': 'If this email is registered, a verification link has been sent.'},
            status=status.HTTP_200_OK,
        )

    if user.is_email_verified:
        return Response(
            {'message': 'This email is already verified.'},
            status=status.HTTP_200_OK,
        )

    try:
        send_verification_email(user)
    except Exception as e:
        print(f"Resend email error: {e}")

    return Response(
        {'message': 'If this email is registered, a verification link has been sent.'},
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────
class LoginRateThrottle(AnonRateThrottle):
    scope = 'login'

@api_view(['POST'])
@throttle_classes([LoginRateThrottle])
@permission_classes([AllowAny])
def login_view(request):
    """
    POST /api/auth/login/
    Body: { "email": "...", "password": "..." }
    Returns access and refresh tokens.
    """
    serializer = LoginSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    email    = serializer.validated_data['email'].lower().strip()
    password = serializer.validated_data['password']

    # Find the user by email first
    try:
        user_obj = CustomUser.objects.get(email=email)
    except CustomUser.DoesNotExist:
        return Response(
            {'error': 'Invalid email or password.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    # Deactivated accounts: Django's authenticate() returns None for them,
    # so check first and give the clear 403 message instead of a generic 401
    if not user_obj.is_active and user_obj.check_password(password):
        return Response(
            {'error': 'Your account has been deactivated. Please contact support.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Authenticate with Django — checks password hash
    # We pass username because Django's authenticate uses USERNAME_FIELD
    # Our USERNAME_FIELD is 'email', so we pass username=email
    user = authenticate(request, username=email, password=password)

    if user is None:
        return Response(
            {'error': 'Invalid email or password.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    if not user.is_active:
        return Response(
            {'error': 'Your account has been deactivated. Please contact support.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Allow login even if email not verified
    # But flag it so frontend can prompt them to verify
    tokens = get_tokens_for_user(user)

    return Response(
        {
            'message': 'Login successful.',
            'user':              UserSerializer(user).data,
            'tokens':            tokens,
            'email_verified':    user.is_email_verified,
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# LOGOUT
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """
    POST /api/auth/logout/
    Body: { "refresh": "<refresh token>" }
    Blacklists the refresh token — user cannot use it again.
    """
    refresh_token = request.data.get('refresh', '').strip()

    if not refresh_token:
        return Response(
            {'error': 'Refresh token is required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response(
            {'message': 'Logged out successfully.'},
            status=status.HTTP_200_OK,
        )
    except TokenError:
        return Response(
            {'error': 'Invalid or already expired token.'},
            status=status.HTTP_400_BAD_REQUEST,
        )


# ─────────────────────────────────────────
# GET CURRENT USER
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me_view(request):
    """
    GET /api/auth/me/
    Returns the currently authenticated user's full profile.
    Requires: Authorization: Bearer <access_token>
    """
    serializer = UserSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


# ─────────────────────────────────────────
# UPDATE PROFILE
# ─────────────────────────────────────────

@api_view(['PATCH', 'PUT'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def update_profile_view(request):
    """
    PATCH /api/auth/profile/update/
    Update current user's profile fields.
    Supports multipart/form-data for profile photo upload.
    """
    serializer = UpdateProfileSerializer(
        request.user,
        data=request.data,
        partial=True,
    )

    if not serializer.is_valid():
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serializer.save()

    return Response(
        {
            'message': 'Profile updated successfully.',
            'user': UserSerializer(request.user).data,
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# CHANGE PASSWORD
# ─────────────────────────────────────────

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def change_password_view(request):
    """
    PUT /api/auth/change-password/
    Body: { old_password, new_password, new_password2 }
    """
    serializer = ChangePasswordSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = request.user

    # Verify old password
    if not user.check_password(serializer.validated_data['old_password']):
        return Response(
            {'error': 'Current password is incorrect.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Set the new password
    user.set_password(serializer.validated_data['new_password'])
    user.save(update_fields=['password'])

    # Generate new tokens since old ones are now invalid
    tokens = get_tokens_for_user(user)

    return Response(
        {
            'message': 'Password changed successfully. Please log in again.',
            'tokens': tokens,
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# PASSWORD RESET
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request_view(request):
    """
    POST /api/auth/password-reset/
    Body: { "email": "user@example.com" }
    Sends a password reset link to the email.
    """
    serializer = PasswordResetRequestSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = serializer.validated_data['email'].lower().strip()

    # Always return the same message whether email exists or not
    # This prevents user enumeration attacks
    response_message = {
        'message': (
            'If an account with this email exists, '
            'a password reset link has been sent.'
        )
    }

    try:
        user = CustomUser.objects.get(email=email)
        send_password_reset_email(user)
    except CustomUser.DoesNotExist:
        pass
    except Exception as e:
        print(f"Password reset email error: {e}")

    return Response(response_message, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm_view(request):
    """
    POST /api/auth/password-reset-confirm/
    Body: { token, new_password, new_password2 }
    Sets a new password using the reset token from email.
    """
    serializer = PasswordResetConfirmSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    token = serializer.validated_data['token']
    user_id = verify_password_reset_token(token)

    if user_id is None:
        return Response(
            {'error': 'This reset link is invalid or has expired. Please request a new one.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        user = CustomUser.objects.get(pk=user_id)
    except CustomUser.DoesNotExist:
        return Response(
            {'error': 'User not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    # Set new password
    user.set_password(serializer.validated_data['new_password'])
    user.save(update_fields=['password'])

    return Response(
        {'message': 'Password reset successful. You can now log in with your new password.'},
        status=status.HTTP_200_OK,
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_users_list(request):
    """GET /api/auth/admin/users/ — List all users (admin only)."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)

    users = CustomUser.objects.all().order_by('-created_at')
    return Response(
        {'users': UserSerializer(users, many=True).data},
        status=status.HTTP_200_OK,
    )


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def admin_set_user_active(request, pk):
    """PATCH /api/auth/admin/users/<id>/  Body: {"is_active": false}  (admin only)."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)
    try:
        target = CustomUser.objects.get(pk=pk)
    except CustomUser.DoesNotExist:
        return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)
    if target.pk == request.user.pk:
        return Response({'error': 'You cannot deactivate your own account.'}, status=status.HTTP_400_BAD_REQUEST)
    value = request.data.get('is_active')
    if not isinstance(value, bool):
        return Response({'error': 'is_active must be true or false.'}, status=status.HTTP_400_BAD_REQUEST)
    target.is_active = value
    target.save(update_fields=['is_active'])
    return Response({'user': UserSerializer(target).data}, status=status.HTTP_200_OK)
