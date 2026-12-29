import os
from datetime import timedelta
from importlib import import_module

import qrcode
from django.conf import settings
from django.contrib import auth
from django.core.cache import cache
from django.db.models import Count, Q
from django.template.loader import render_to_string
from django.utils.decorators import method_decorator
from django.utils.timezone import now
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from otpauth import OtpAuth

from problem.models import Problem
from submission.models import JudgeStatus, Submission
from utils.constants import ContestRuleType
from options.options import SysOptions
from utils.api import APIView, validate_serializer, CSRFExemptAPIView
from utils.cache import cache
from utils.captcha import Captcha
from utils.shortcuts import rand_str, img2base64, datetime2str
from ..decorators import login_required
from ..models import User, UserProfile, AdminType
from ..serializers import (ApplyResetPasswordSerializer, ResetPasswordSerializer,
                           UserChangePasswordSerializer, UserLoginSerializer,
                           UserRegisterSerializer, UsernameOrEmailCheckSerializer,
                           RankInfoSerializer, UserChangeEmailSerializer, SSOSerializer)
from ..serializers import (TwoFactorAuthCodeSerializer, UserProfileSerializer,
                           EditUserProfileSerializer, ImageUploadForm)
from ..tasks import send_email_async


class UserProfileAPI(APIView):
    @method_decorator(ensure_csrf_cookie)
    def get(self, request, **kwargs):
        """
        判断是否登录， 若登录返回用户信息
        """
        user = request.user
        if not user.is_authenticated:
            return self.success()
        show_real_name = False
        username = request.GET.get("username")
        try:
            if username:
                user = User.objects.get(username=username, is_disabled=False)
            else:
                user = request.user
                # api返回的是自己的信息，可以返real_name
                show_real_name = True
        except User.DoesNotExist:
            return self.error("User does not exist")
        return self.success(UserProfileSerializer(user.userprofile, show_real_name=show_real_name).data)

    @validate_serializer(EditUserProfileSerializer)
    @login_required
    def put(self, request):
        data = request.data
        user_profile = request.user.userprofile
        for k, v in data.items():
            setattr(user_profile, k, v)
        user_profile.save()
        return self.success(UserProfileSerializer(user_profile, show_real_name=True).data)


class AvatarUploadAPI(APIView):
    request_parsers = ()

    @login_required
    def post(self, request):
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            avatar = form.cleaned_data["image"]
        else:
            return self.error("Invalid file content")
        if avatar.size > 2 * 1024 * 1024:
            return self.error("Picture is too large")
        suffix = os.path.splitext(avatar.name)[-1].lower()
        if suffix not in [".gif", ".jpg", ".jpeg", ".bmp", ".png"]:
            return self.error("Unsupported file format")

        name = rand_str(10) + suffix
        with open(os.path.join(settings.AVATAR_UPLOAD_DIR, name), "wb") as img:
            for chunk in avatar:
                img.write(chunk)
        user_profile = request.user.userprofile

        user_profile.avatar = f"{settings.AVATAR_URI_PREFIX}/{name}"
        user_profile.save()
        return self.success("Succeeded")


class TwoFactorAuthAPI(APIView):
    @login_required
    def get(self, request):
        """
        Get QR code
        """
        user = request.user
        if user.two_factor_auth:
            return self.error("2FA is already turned on")
        token = rand_str()
        user.tfa_token = token
        user.save()

        label = f"{SysOptions.website_name_shortcut}:{user.username}"
        image = qrcode.make(OtpAuth(token).to_uri("totp", label, SysOptions.website_name.replace(" ", "")))
        return self.success(img2base64(image))

    @login_required
    @validate_serializer(TwoFactorAuthCodeSerializer)
    def post(self, request):
        """
        Open 2FA
        """
        code = request.data["code"]
        user = request.user
        if OtpAuth(user.tfa_token).valid_totp(code):
            user.two_factor_auth = True
            user.save()
            return self.success("Succeeded")
        else:
            return self.error("Invalid code")

    @login_required
    @validate_serializer(TwoFactorAuthCodeSerializer)
    def put(self, request):
        code = request.data["code"]
        user = request.user
        if not user.two_factor_auth:
            return self.error("2FA is already turned off")
        if OtpAuth(user.tfa_token).valid_totp(code):
            user.two_factor_auth = False
            user.save()
            return self.success("Succeeded")
        else:
            return self.error("Invalid code")


class CheckTFARequiredAPI(APIView):
    @validate_serializer(UsernameOrEmailCheckSerializer)
    def post(self, request):
        """
        Check TFA is required
        """
        data = request.data
        result = False
        if data.get("username"):
            try:
                user = User.objects.get(username=data["username"])
                result = user.two_factor_auth
            except User.DoesNotExist:
                pass
        return self.success({"result": result})


class UserLoginAPI(APIView):
    @validate_serializer(UserLoginSerializer)
    def post(self, request):
        """
        User login api
        """
        data = request.data
        username = data["username"]
        fail_key = "login_fail:%s" % username
        client_ip = getattr(request, "ip", None) or request.META.get("REMOTE_ADDR", "")
        ip_fail_key = "login_fail_ip:%s" % client_ip if client_ip else None
        try:
            fail_count = int(cache.get(fail_key) or 0)
            ip_fail_count = int(cache.get(ip_fail_key) or 0) if ip_fail_key else 0
        except Exception:
            fail_count = 0
            ip_fail_count = 0
        if fail_count >= 5:
            return self.error("登录失败次数过多，请 5 分钟后再试")
        # 同一 IP 大量失败通常意味着撞库/喷洒，阈值放宽避免误伤共用出口的机房与学校
        if ip_fail_count >= 50:
            return self.error("登录失败次数过多，请 5 分钟后再试")
        user = auth.authenticate(username=username, password=data["password"])
        # None is returned if username or password is wrong
        if user:
            if user.is_disabled:
                return self.error("Your account has been disabled")
            if not user.two_factor_auth:
                auth.login(request, user)
                try:
                    cache.delete(fail_key)
                    if ip_fail_key:
                        cache.delete(ip_fail_key)
                except Exception:
                    pass
                return self.success("Succeeded")

            # `tfa_code` not in post data
            if user.two_factor_auth and "tfa_code" not in data:
                return self.error("tfa_required")

            if OtpAuth(user.tfa_token).valid_totp(data["tfa_code"]):
                auth.login(request, user)
                return self.success("Succeeded")
            else:
                return self.error("Invalid two factor verification code")
        else:
            try:
                cache.set(fail_key, fail_count + 1, 300)
                if ip_fail_key:
                    cache.set(ip_fail_key, ip_fail_count + 1, 300)
            except Exception:
                pass
            return self.error("Invalid username or password")


class UserLogoutAPI(APIView):
    def get(self, request):
        auth.logout(request)
        return self.success()


class UsernameOrEmailCheck(APIView):
    @validate_serializer(UsernameOrEmailCheckSerializer)
    def post(self, request):
        """
        check username or email is duplicate
        """
        data = request.data
        # True means already exist.
        result = {
            "username": False,
            "email": False
        }
        if data.get("username"):
            result["username"] = User.objects.filter(username=data["username"].lower()).exists()
        if data.get("email"):
            result["email"] = User.objects.filter(email=data["email"].lower()).exists()
        return self.success(result)


class UserRegisterAPI(APIView):
    @validate_serializer(UserRegisterSerializer)
    def post(self, request):
        """
        User register api
        """
        if not SysOptions.allow_register:
            return self.error("注册功能暂时关闭，请联系管理员开通账号")

        data = request.data
        data["username"] = data["username"].lower()
        data["email"] = data["email"].lower()
        captcha = Captcha(request)
        if not captcha.check(data["captcha"]):
            return self.error("Invalid captcha")
        if User.objects.filter(username=data["username"]).exists():
            return self.error("Username already exists")
        if User.objects.filter(email=data["email"]).exists():
            return self.error("Email already exists")
        user = User.objects.create(username=data["username"], email=data["email"])
        user.set_password(data["password"])
        user.save()
        UserProfile.objects.create(user=user)
        return self.success("Succeeded")


class UserChangeEmailAPI(APIView):
    @validate_serializer(UserChangeEmailSerializer)
    @login_required
    def post(self, request):
        data = request.data
        user = auth.authenticate(username=request.user.username, password=data["password"])
        if user:
            if user.two_factor_auth:
                if "tfa_code" not in data:
                    return self.error("tfa_required")
                if not OtpAuth(user.tfa_token).valid_totp(data["tfa_code"]):
                    return self.error("Invalid two factor verification code")
            data["new_email"] = data["new_email"].lower()
            if User.objects.filter(email=data["new_email"]).exists():
                return self.error("The email is owned by other account")
            user.email = data["new_email"]
            user.save()
            return self.success("Succeeded")
        else:
            return self.error("Wrong password")


class UserChangePasswordAPI(APIView):
    @validate_serializer(UserChangePasswordSerializer)
    @login_required
    def post(self, request):
        """
        User change password api
        """
        data = request.data
        username = request.user.username
        user = auth.authenticate(username=username, password=data["old_password"])
        if user:
            if user.two_factor_auth:
                if "tfa_code" not in data:
                    return self.error("tfa_required")
                if not OtpAuth(user.tfa_token).valid_totp(data["tfa_code"]):
                    return self.error("Invalid two factor verification code")
            user.set_password(data["new_password"])
            user.save()
            return self.success("Succeeded")
        else:
            return self.error("Invalid old password")


class ApplyResetPasswordAPI(APIView):
    @validate_serializer(ApplyResetPasswordSerializer)
    def post(self, request):
        if request.user.is_authenticated:
            return self.error("You have already logged in, are you kidding me? ")
        data = request.data
        captcha = Captcha(request)
        if not captcha.check(data["captcha"]):
            return self.error("Invalid captcha")
        try:
            user = User.objects.get(email__iexact=data["email"])
        except User.DoesNotExist:
            return self.error("User does not exist")
        if user.reset_password_token_expire_time and 0 < int(
                (user.reset_password_token_expire_time - now()).total_seconds()) < 20 * 60:
            return self.error("You can only reset password once per 20 minutes")
        user.reset_password_token = rand_str()
        user.reset_password_token_expire_time = now() + timedelta(minutes=20)
        user.save()
        render_data = {
            "username": user.username,
            "website_name": SysOptions.website_name,
            "link": f"{SysOptions.website_base_url}/reset-password/{user.reset_password_token}"
        }
        email_html = render_to_string("reset_password_email.html", render_data)
        send_email_async.send(from_name=SysOptions.website_name_shortcut,
                              to_email=user.email,
                              to_name=user.username,
                              subject="Reset your password",
                              content=email_html)
        return self.success("Succeeded")


class ResetPasswordAPI(APIView):
    @validate_serializer(ResetPasswordSerializer)
    def post(self, request):
        data = request.data
        captcha = Captcha(request)
        if not captcha.check(data["captcha"]):
            return self.error("Invalid captcha")
        try:
            user = User.objects.get(reset_password_token=data["token"])
        except User.DoesNotExist:
            return self.error("Token does not exist")
        if user.reset_password_token_expire_time < now():
            return self.error("Token has expired")
        user.reset_password_token = None
        user.two_factor_auth = False
        user.set_password(data["password"])
        user.save()
        return self.success("Succeeded")


class SessionManagementAPI(APIView):
    @login_required
    def get(self, request):
        engine = import_module(settings.SESSION_ENGINE)
        session_store = engine.SessionStore
        current_session = request.session.session_key
        session_keys = request.user.session_keys
        result = []
        modified = False
        for key in session_keys[:]:
            session = session_store(key)
            # session does not exist or is expiry
            if not session._session:
                session_keys.remove(key)
                modified = True
                continue

            s = {}
            if current_session == key:
                s["current_session"] = True
            s["ip"] = session["ip"]
            s["user_agent"] = session["user_agent"]
            s["last_activity"] = datetime2str(session["last_activity"])
            s["session_key"] = key
            result.append(s)
        if modified:
            request.user.save()
        return self.success(result)

    @login_required
    def delete(self, request):
        session_key = request.GET.get("session_key")
        if not session_key:
            return self.error("Parameter Error")
        request.session.delete(session_key)
        if session_key in request.user.session_keys:
            request.user.session_keys.remove(session_key)
            request.user.save()
            return self.success("Succeeded")
        else:
            return self.error("Invalid session_key")


class UserRankAPI(APIView):
    def get(self, request):
        rule_type = request.GET.get("rule")
        if rule_type not in ContestRuleType.choices():
            rule_type = ContestRuleType.ACM
        offset = int(request.GET.get("offset") or 0)
        limit = int(request.GET.get("limit") or 10)
        cache_key = "user_rank:%s:%s:%s" % (rule_type, offset, limit)
        cached = cache.get(cache_key)
        if cached is not None:
            return self.success(cached)
        profiles = UserProfile.objects.filter(user__admin_type=AdminType.REGULAR_USER, user__is_disabled=False) \
            .select_related("user")
        if rule_type == ContestRuleType.ACM:
            profiles = profiles.filter(submission_number__gt=0).order_by("-accepted_number", "submission_number")
        else:
            profiles = profiles.filter(total_score__gt=0).order_by("-total_score")
        data = self.paginate_data(request, profiles, RankInfoSerializer)
        cache.set(cache_key, data, 30)
        return self.success(data)


class RecentUserRankAPI(APIView):
    """
    最近刷题榜单：统计最近 N 天内（仅统计非比赛提交）每位用户 AC 的题目数与提交数
    """

    def get(self, request):
        days = request.GET.get("days")
        limit = request.GET.get("limit")
        try:
            days = int(days)
        except (TypeError, ValueError):
            days = 7
        try:
            limit = int(limit)
        except (TypeError, ValueError):
            limit = 10
        days = min(max(days, 1), 30)
        limit = min(max(limit, 1), 50)

        cache_key = f"recent_user_rank_{days}_{limit}"
        results = cache.get(cache_key)
        if results is None:
            since = now() - timedelta(days=days)
            rows = (Submission.objects
                    .filter(create_time__gte=since, contest__isnull=True)
                    .values("user_id")
                    .annotate(accepted_number=Count("problem_id", distinct=True,
                                                    filter=Q(result=JudgeStatus.ACCEPTED)),
                              submission_number=Count("id"))
                    .filter(accepted_number__gt=0)
                    .order_by("-accepted_number", "submission_number")
                    .values("user_id", "accepted_number", "submission_number")[:limit * 3])
            users = User.objects.in_bulk([row["user_id"] for row in rows])
            results = []
            for row in rows:
                user = users.get(row["user_id"])
                if user is None or user.is_disabled or user.admin_type != AdminType.REGULAR_USER:
                    continue
                results.append({"user": {"id": user.id, "username": user.username},
                                "accepted_number": row["accepted_number"],
                                "submission_number": row["submission_number"]})
                if len(results) >= limit:
                    break
            cache.set(cache_key, results, 60)
        return self.success({"results": results, "days": days})


class ProfileProblemDisplayIDRefreshAPI(APIView):
    @login_required
    def get(self, request):
        profile = request.user.userprofile
        acm_problems = profile.acm_problems_status.get("problems", {})
        oi_problems = profile.oi_problems_status.get("problems", {})
        ids = list(acm_problems.keys()) + list(oi_problems.keys())
        if not ids:
            return self.success()
        display_ids = Problem.objects.filter(id__in=ids, visible=True).values_list("_id", flat=True)
        id_map = dict(zip(ids, display_ids))
        for k, v in acm_problems.items():
            v["_id"] = id_map[k]
        for k, v in oi_problems.items():
            v["_id"] = id_map[k]
        profile.save(update_fields=["acm_problems_status", "oi_problems_status"])
        return self.success()


class OpenAPIAppkeyAPI(APIView):
    @login_required
    def post(self, request):
        user = request.user
        if not user.open_api:
            return self.error("OpenAPI function is truned off for you")
        api_appkey = rand_str()
        user.open_api_appkey = api_appkey
        user.save()
        return self.success({"appkey": api_appkey})


class SSOAPI(CSRFExemptAPIView):
    @login_required
    def get(self, request):
        token = rand_str()
        request.user.auth_token = token
        request.user.save()
        return self.success({"token": token})

    @method_decorator(csrf_exempt)
    @validate_serializer(SSOSerializer)
    def post(self, request):
        try:
            user = User.objects.get(auth_token=request.data["token"])
        except User.DoesNotExist:
            return self.error("User does not exist")
        return self.success({"username": user.username, "avatar": user.userprofile.avatar, "admin_type": user.admin_type})


class AISettingsAPI(APIView):
    """教师个人 AI 配置：仅能查看/修改自己的 DeepSeek API Key 与默认模型。"""

    def _serialize(self, profile):
        from submission.ai_service import AI_MODELS
        key = profile.ai_api_key or ""
        masked = ""
        if key:
            if len(key) > 12:
                masked = key[:6] + "****" + key[-4:]
            else:
                masked = key[:2] + "****"
        return {
            "has_ai_api_key": bool(key),
            "ai_api_key_masked": masked,
            "ai_default_model": profile.ai_default_model or "Pro",
            "ai_points": round(float(profile.ai_points or 0), 2),
            "models": [{"name": m["name"], "cost": m["cost"]} for m in AI_MODELS],
        }

    @login_required
    def get(self, request):
        if not request.user.is_admin_role():
            return self.error("只有教师可以配置 AI API 密钥")
        return self.success(self._serialize(request.user.userprofile))

    @login_required
    def put(self, request):
        if not request.user.is_admin_role():
            return self.error("只有教师可以配置 AI API 密钥")
        from submission.ai_service import MODEL_MAP
        data = request.data
        profile = request.user.userprofile
        if "ai_default_model" in data:
            name = str(data.get("ai_default_model") or "").strip()
            if name not in MODEL_MAP:
                return self.error("不支持的 AI 模型")
            profile.ai_default_model = name
        if data.get("clear_ai_api_key"):
            profile.ai_api_key = ""
        else:
            key = data.get("ai_api_key")
            if key is not None and str(key).strip():
                key = str(key).strip()
                if not key.startswith("sk-") or len(key) < 20:
                    return self.error("仅支持 DeepSeek API 密钥（格式应以 sk- 开头，请到 DeepSeek 开放平台获取）")
                if len(key) > 256:
                    return self.error("API Key 过长")
                profile.ai_api_key = key
        profile.save(update_fields=["ai_api_key", "ai_default_model"])
        return self.success(self._serialize(profile))


class UserTitleMapAPI(APIView):
    """公开的用户称号映射：username -> 称号定义，供用户端在各处用户名后显示称号。"""

    def get(self, request):
        profiles = UserProfile.objects.filter(title__isnull=False).select_related("user", "title")
        titles = {}
        users = {}
        for profile in profiles:
            title = profile.title
            if not title:
                continue
            titles[str(title.id)] = {"id": title.id, "name": title.name, "icon": title.icon,
                                     "bg_color": title.bg_color or "#101c2e"}
            users[profile.user.username] = title.id
        return self.success({"titles": titles, "users": users})


class NotificationAPI(APIView):
    """当前登录用户的消息通知：列表、未读数、标记已读/全部已读。"""

    @login_required
    def get(self, request):
        qs = request.user.notifications.all()
        unread_count = qs.filter(is_read=False).count()
        results = [{
            "id": item.id,
            "kind": item.kind,
            "title": item.title,
            "content": item.content,
            "link": item.link,
            "is_read": item.is_read,
            "create_time": item.create_time.isoformat() if item.create_time else None,
        } for item in qs[:50]]
        return self.success({"results": results, "unread_count": unread_count})

    @login_required
    def post(self, request):
        if request.data.get("all"):
            request.user.notifications.filter(is_read=False).update(is_read=True)
        else:
            notification = request.user.notifications.filter(id=request.data.get("id")).first()
            if not notification:
                return self.error("通知不存在")
            if not notification.is_read:
                notification.is_read = True
                notification.save(update_fields=["is_read"])
        unread_count = request.user.notifications.filter(is_read=False).count()
        return self.success({"unread_count": unread_count})
