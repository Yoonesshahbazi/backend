from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import DatabaseError, transaction
from rest_framework import permissions, serializers, status, views
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.common.auth_cookies import SCOPE_USER, clear_auth_cookie, set_auth_cookie
from apps.common.authentication import OptionalTokenAuthentication

from .models import Profile, generate_referral_code, random_avatar_path

User = get_user_model()


def user_payload(user):
    phone = ''
    avatar = ''
    referral_code = ''
    successful_invites = 0
    try:
        profile = user.profile
        profile.ensure_defaults()
        phone = profile.phone or ''
        avatar = profile.avatar or ''
        referral_code = profile.referral_code or ''
        successful_invites = Profile.objects.filter(referred_by=user).count()
    except Profile.DoesNotExist:
        pass
    return {
        'id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'phone': phone,
        'email': user.email or '',
        'avatar': avatar,
        'referral_code': referral_code,
        'successful_invites': successful_invites,
    }


class RegisterSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)
    referral_code = serializers.CharField(
        required=False, allow_blank=True, max_length=16, write_only=True
    )

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('این نام کاربری قبلاً ثبت شده است.')
        return value.strip()

    def validate_phone(self, value):
        phone = value.strip().replace(' ', '')
        if Profile.objects.filter(phone=phone).exists():
            raise serializers.ValidationError('این شماره تلفن قبلاً ثبت شده است.')
        if not phone.isdigit() or len(phone) < 10:
            raise serializers.ValidationError('شماره تلفن معتبر نیست.')
        return phone

    def validate_referral_code(self, value):
        code = (value or '').strip().lower()
        if not code:
            return ''
        return code

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'رمز و تکرار آن یکسان نیست.'})
        try:
            validate_password(attrs['password'])
        except DjangoValidationError as e:
            raise serializers.ValidationError({'password': list(e.messages)}) from e
        return attrs


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=6)
    new_password_confirm = serializers.CharField(write_only=True, min_length=6)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError(
                {'new_password_confirm': 'رمز جدید و تکرار آن یکسان نیست.'}
            )
        user = self.context.get('target_user') or self.context['request'].user
        try:
            validate_password(attrs['new_password'], user=user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({'new_password': list(e.messages)}) from e
        return attrs


class ChangePasswordIdentitySerializer(ChangePasswordSerializer):
    username = serializers.CharField()

    def validate_username(self, value):
        username = value.strip()
        if not User.objects.filter(username__iexact=username).exists():
            raise serializers.ValidationError('کاربری با این نام کاربری یافت نشد.')
        return username


def _normalize_phone(raw: str) -> str:
    return (raw or '').strip().replace(' ', '').translate(
        str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
    )


class ForgotPasswordSerializer(serializers.Serializer):
    username = serializers.CharField()
    phone = serializers.CharField(max_length=20)
    new_password = serializers.CharField(write_only=True, min_length=6)
    new_password_confirm = serializers.CharField(write_only=True, min_length=6)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError(
                {'new_password_confirm': 'رمز جدید و تکرار آن یکسان نیست.'}
            )
        username = attrs['username'].strip()
        phone = _normalize_phone(attrs['phone'])
        if not phone.isdigit() or len(phone) < 10:
            raise serializers.ValidationError({'phone': ['شماره تلفن معتبر نیست.']})
        user = User.objects.filter(username__iexact=username).select_related('profile').first()
        if not user:
            raise serializers.ValidationError(
                {'detail': 'نام کاربری یا شماره تلفن درست نیست.'}
            )
        profile_phone = ''
        try:
            profile_phone = _normalize_phone(user.profile.phone or '')
        except Profile.DoesNotExist:
            pass
        if profile_phone != phone:
            raise serializers.ValidationError(
                {'detail': 'نام کاربری یا شماره تلفن درست نیست.'}
            )
        try:
            validate_password(attrs['new_password'], user=user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({'new_password': list(e.messages)}) from e
        attrs['user'] = user
        return attrs


class RegisterView(views.APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    @transaction.atomic
    def post(self, request):
        # Accept camelCase aliases before serializer (parser usually handles this).
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        if 'referralCode' in data and 'referral_code' not in data:
            data['referral_code'] = data.get('referralCode')
        if 'ref' in data and not data.get('referral_code'):
            data['referral_code'] = data.get('ref')

        ser = RegisterSerializer(data=data)
        ser.is_valid(raise_exception=True)
        payload = ser.validated_data

        referrer = None
        ref_code = (payload.get('referral_code') or '').strip().lower()
        if ref_code:
            referrer_profile = (
                Profile.objects.select_related('user')
                .filter(referral_code__iexact=ref_code)
                .first()
            )
            if referrer_profile and referrer_profile.user_id:
                referrer = referrer_profile.user

        user = User.objects.create_user(
            username=payload['username'],
            password=payload['password'],
            first_name=payload['first_name'].strip(),
            last_name=payload['last_name'].strip(),
            is_staff=False,
            is_superuser=False,
        )
        Profile.objects.update_or_create(
            user=user,
            defaults={
                'phone': payload['phone'],
                'avatar': random_avatar_path(),
                'referral_code': generate_referral_code(),
                'referred_by': referrer,
            },
        )
        token, _ = Token.objects.get_or_create(user=user)
        resp = Response(
            {
                'ok': True,
                'auth': 'cookie',
                'user': user_payload(user),
                'message': 'ثبت‌نام با موفقیت انجام شد.',
            },
            status=status.HTTP_201_CREATED,
        )
        set_auth_cookie(resp, SCOPE_USER, token.key)
        return resp


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        ser = LoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = authenticate(
            username=ser.validated_data['username'],
            password=ser.validated_data['password'],
        )
        if not user:
            return Response(
                {'detail': 'نام کاربری یا رمز عبور نادرست است.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        token, _ = Token.objects.get_or_create(user=user)
        resp = Response(
            {
                'ok': True,
                'auth': 'cookie',
                'user': user_payload(user),
                'message': 'ورود با موفقیت انجام شد.',
            }
        )
        set_auth_cookie(resp, SCOPE_USER, token.key)
        return resp


class MeView(views.APIView):
    """Public session probe — guests get 200 + null so the SPA console is not a 401."""

    authentication_classes = [OptionalTokenAuthentication]
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        user = request.user
        if not user or not getattr(user, 'is_authenticated', False):
            return Response({})
        return Response(user_payload(user))


class LogoutView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        resp = Response({'detail': 'خروج انجام شد.'})
        clear_auth_cookie(resp, SCOPE_USER)
        return resp


def _change_password_for_user(user, new_password):
    try:
        user.set_password(new_password)
        user.save()
        Token.objects.filter(user=user).delete()
        token = Token.objects.create(user=user)
    except DatabaseError as exc:
        if 'read-only' in str(exc).lower():
            return Response(
                {
                    'detail': (
                        'دیتابیس موقتاً فقط‌خواندنی است؛ '
                        'تا وقتی از پنل آروان writable نشود، رمز ذخیره نمی‌شود.'
                    )
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        raise
    resp = Response(
        {
            'ok': True,
            'auth': 'cookie',
            'message': 'رمز عبور با موفقیت تغییر کرد.',
        }
    )
    set_auth_cookie(resp, SCOPE_USER, token.key)
    return resp


class ChangePasswordView(views.APIView):
    authentication_classes = [OptionalTokenAuthentication]
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        user = request.user if getattr(request.user, 'is_authenticated', False) else None
        if user:
            ser = ChangePasswordSerializer(data=request.data, context={'request': request})
            ser.is_valid(raise_exception=True)
            if not user.check_password(ser.validated_data['old_password']):
                return Response(
                    {'old_password': ['رمز فعلی نادرست است.']},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            return _change_password_for_user(user, ser.validated_data['new_password'])

        ser = ChangePasswordIdentitySerializer(data=request.data, context={'request': request})
        ser.is_valid(raise_exception=True)
        user = User.objects.get(username__iexact=ser.validated_data['username'])
        if not user.check_password(ser.validated_data['old_password']):
            return Response(
                {'old_password': ['رمز فعلی نادرست است.']},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return _change_password_for_user(
            user,
            ser.validated_data['new_password'],
        )


class ForgotPasswordView(views.APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        ser = ForgotPasswordSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.validated_data['user']
        return _change_password_for_user(user, ser.validated_data['new_password'])
