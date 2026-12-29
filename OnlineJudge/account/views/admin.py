import os
import re
import xlsxwriter

from django.db import transaction, IntegrityError
from django.db.models import Q
from django.http import HttpResponse
from django.contrib.auth.hashers import make_password

from submission.models import Submission
from utils.api import APIView, validate_serializer
from utils.shortcuts import rand_str

from ..decorators import super_admin_required
from ..models import AdminType, ProblemPermission, User, UserProfile, UserTitle
from ..serializers import EditUserSerializer, UserAdminSerializer, GenerateUserSerializer
from ..serializers import ImportUserSeralizer


class UserAdminAPI(APIView):
    @validate_serializer(ImportUserSeralizer)
    @super_admin_required
    def post(self, request):
        """
        Import User
        """
        data = request.data["users"]

        user_list = []
        for user_data in data:
            if len(user_data) != 4 or len(user_data[0]) > 32:
                return self.error(f"Error occurred while processing data '{user_data}'")
            user_list.append(User(username=user_data[0], password=make_password(user_data[1]), email=user_data[2]))

        try:
            with transaction.atomic():
                ret = User.objects.bulk_create(user_list)
                UserProfile.objects.bulk_create([UserProfile(user=ret[i], real_name=data[i][3]) for i in range(len(ret))])
            return self.success()
        except IntegrityError as e:
            # Extract detail from exception message
            #    duplicate key value violates unique constraint "user_username_key"
            #    DETAIL:  Key (username)=(root11) already exists.
            return self.error(str(e).split("\n")[1])

    @validate_serializer(EditUserSerializer)
    @super_admin_required
    def put(self, request):
        """
        Edit user api
        """
        data = request.data
        try:
            user = User.objects.get(id=data["id"])
        except User.DoesNotExist:
            return self.error("User does not exist")
        if User.objects.filter(username=data["username"].lower()).exclude(id=user.id).exists():
            return self.error("Username already exists")
        if User.objects.filter(email=data["email"].lower()).exclude(id=user.id).exists():
            return self.error("Email already exists")

        pre_username = user.username
        user.username = data["username"].lower()
        user.email = data["email"].lower()
        user.admin_type = data["admin_type"]
        user.is_disabled = data["is_disabled"]

        if data["admin_type"] == AdminType.ADMIN:
            user.problem_permission = data["problem_permission"]
        elif data["admin_type"] == AdminType.SUPER_ADMIN:
            user.problem_permission = ProblemPermission.ALL
        else:
            user.problem_permission = ProblemPermission.NONE

        if data["password"]:
            user.set_password(data["password"])

        if data["open_api"]:
            # Avoid reset user appkey after saving changes
            if not user.open_api:
                user.open_api_appkey = rand_str()
        else:
            user.open_api_appkey = None
        user.open_api = data["open_api"]

        if data["two_factor_auth"]:
            # Avoid reset user tfa_token after saving changes
            if not user.two_factor_auth:
                user.tfa_token = rand_str()
        else:
            user.tfa_token = None

        user.two_factor_auth = data["two_factor_auth"]

        user.save()
        if pre_username != user.username:
            Submission.objects.filter(username=pre_username).update(username=user.username)

        UserProfile.objects.filter(user=user).update(real_name=data["real_name"])
        return self.success(UserAdminSerializer(user).data)

    @super_admin_required
    def get(self, request):
        """
        User list api / Get user by id
        """
        user_id = request.GET.get("id")
        if user_id:
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return self.error("User does not exist")
            return self.success(UserAdminSerializer(user).data)

        user = User.objects.all().order_by("-create_time")

        keyword = request.GET.get("keyword", None)
        if keyword:
            user = user.filter(Q(username__icontains=keyword) |
                               Q(userprofile__real_name__icontains=keyword) |
                               Q(email__icontains=keyword))
        return self.success(self.paginate_data(request, user, UserAdminSerializer))

    @super_admin_required
    def delete(self, request):
        id = request.GET.get("id")
        if not id:
            return self.error("Invalid Parameter, id is required")
        ids = id.split(",")
        if str(request.user.id) in ids:
            return self.error("Current user can not be deleted")
        User.objects.filter(id__in=ids).delete()
        return self.success()


class GenerateUserAPI(APIView):
    @super_admin_required
    def get(self, request):
        """
        download users excel
        """
        file_id = request.GET.get("file_id")
        if not file_id:
            return self.error("Invalid Parameter, file_id is required")
        if not re.match(r"^[a-zA-Z0-9]+$", file_id):
            return self.error("Illegal file_id")
        file_path = f"/tmp/{file_id}.xlsx"
        if not os.path.isfile(file_path):
            return self.error("File does not exist")
        with open(file_path, "rb") as f:
            raw_data = f.read()
        os.remove(file_path)
        response = HttpResponse(raw_data)
        response["Content-Disposition"] = "attachment; filename=users.xlsx"
        response["Content-Type"] = "application/xlsx"
        return response

    @validate_serializer(GenerateUserSerializer)
    @super_admin_required
    def post(self, request):
        """
        Generate User
        """
        data = request.data
        prefix = data["prefix"]
        suffix = data["suffix"]
        number_from = data.get("number_from")
        number_to = data.get("number_to")

        if number_from is None and number_to is None:
            # 不填编号：只生成一个用户，用户名 = 前缀 + 后缀
            if not prefix and not suffix:
                return self.error("Please fill in the prefix or suffix, or provide number range")
            if len(prefix) + len(suffix) > 32:
                return self.error("Username should not more than 32 characters")
            usernames = [f"{prefix}{suffix}"]
        else:
            start = number_from if number_from is not None else number_to
            end = number_to if number_to is not None else number_from
            start = max(1, start)
            end = max(1, end)
            if start > end:
                return self.error("Start number must be lower than end number")
            number_max_length = max(len(str(start)), len(str(end)))
            if number_max_length + len(prefix) + len(suffix) > 32:
                return self.error("Username should not more than 32 characters")
            usernames = [f"{prefix}{number}{suffix}" for number in range(start, end + 1)]

        file_id = rand_str(8)
        filename = f"/tmp/{file_id}.xlsx"
        workbook = xlsxwriter.Workbook(filename)
        worksheet = workbook.add_worksheet()
        worksheet.set_column("A:B", 20)
        worksheet.write("A1", "Username")
        worksheet.write("B1", "Password")
        i = 1

        user_list = []
        raw_password = "12345678"
        for username in usernames:
            user = User(username=username, password=make_password(raw_password))
            user.raw_password = raw_password
            user_list.append(user)

        try:
            with transaction.atomic():

                ret = User.objects.bulk_create(user_list)
                UserProfile.objects.bulk_create([UserProfile(user=user) for user in ret])
                for item in user_list:
                    worksheet.write_string(i, 0, item.username)
                    worksheet.write_string(i, 1, item.raw_password)
                    i += 1
                workbook.close()
                return self.success({"file_id": file_id})
        except IntegrityError as e:
            # Extract detail from exception message
            #    duplicate key value violates unique constraint "user_username_key"
            #    DETAIL:  Key (username)=(root11) already exists.
            return self.error(str(e).split("\n")[1])


BUILTIN_TITLE_ICONS = {
    "/static/badges/01-bronze.svg",
    "/static/badges/02-silver.svg",
    "/static/badges/03-emerald.svg",
    "/static/badges/04-amethyst.svg",
    "/static/badges/05-flame.svg",
    "/static/badges/06-gold.svg",
}
MAX_TITLE_ICON_LENGTH = 1024 * 1024
DEFAULT_TITLE_BG_COLOR = "#101c2e"


def _validate_title_payload(data):
    name = str(data.get("name") or "").strip()
    icon = str(data.get("icon") or "").strip()
    bg_color = str(data.get("bg_color") or "").strip() or DEFAULT_TITLE_BG_COLOR
    if not name:
        return None, None, None, "称号名称不能为空"
    if len(name) > 32:
        return None, None, None, "称号名称不能超过 32 个字符"
    if not icon:
        return None, None, None, "请选择或上传称号图标"
    if icon not in BUILTIN_TITLE_ICONS:
        if not re.match(r"^data:image/(svg\+xml|png|jpeg|jpg|webp|gif);base64,", icon):
            return None, None, None, "不支持的图标格式，请选择内置徽章或上传 SVG/PNG/JPG/WebP/GIF 图片"
        if len(icon) > MAX_TITLE_ICON_LENGTH:
            return None, None, None, "图标文件过大，请上传不超过 512KB 的图片"
    if len(bg_color) == 4 and bg_color.startswith("#"):
        bg_color = "#" + "".join(ch * 2 for ch in bg_color[1:])
    if not re.match(r"^#[0-9A-Fa-f]{6}$", bg_color):
        return None, None, None, "背景颜色格式不正确，请使用 #RRGGBB 格式"
    bg_color = bg_color.upper()
    return name, icon, bg_color, None


class UserTitleAdminAPI(APIView):
    """超级管理员自定义称号（名称与图标）的增删改查。"""

    def _serialize(self, title):
        return {
            "id": title.id,
            "name": title.name,
            "icon": title.icon,
            "bg_color": title.bg_color or DEFAULT_TITLE_BG_COLOR,
            "user_count": title.users.count(),
            "create_time": title.create_time.isoformat() if title.create_time else None,
        }

    @super_admin_required
    def get(self, request):
        return self.success([self._serialize(t) for t in UserTitle.objects.all().order_by("id")])

    @super_admin_required
    def post(self, request):
        name, icon, bg_color, error = _validate_title_payload(request.data)
        if error:
            return self.error(error)
        try:
            title = UserTitle.objects.create(name=name, icon=icon, bg_color=bg_color, created_by=request.user)
        except IntegrityError:
            return self.error("称号名称已存在，请换一个名称")
        return self.success(self._serialize(title))

    @super_admin_required
    def put(self, request):
        title_id = request.data.get("id")
        title = UserTitle.objects.filter(id=title_id).first()
        if not title:
            return self.error("称号不存在")
        name, icon, bg_color, error = _validate_title_payload(request.data)
        if error:
            return self.error(error)
        title.name = name
        title.icon = icon
        title.bg_color = bg_color
        try:
            title.save(update_fields=["name", "icon", "bg_color", "update_time"])
        except IntegrityError:
            return self.error("称号名称已存在，请换一个名称")
        return self.success(self._serialize(title))

    @super_admin_required
    def delete(self, request):
        title_id = request.GET.get("id")
        title = UserTitle.objects.filter(id=title_id).first()
        if not title:
            return self.error("称号不存在")
        title.delete()
        return self.success()


class UserTitleAssignAPI(APIView):
    """超级管理员给指定用户授予/取消称号。"""

    @super_admin_required
    def post(self, request):
        user_id = request.data.get("user_id")
        title_id = request.data.get("title_id")
        user = User.objects.filter(id=user_id).first()
        if not user:
            return self.error("用户不存在")
        title = None
        if title_id not in (None, "", 0, "0"):
            title = UserTitle.objects.filter(id=title_id).first()
            if not title:
                return self.error("称号不存在")
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.title = title
        profile.save(update_fields=["title"])
        return self.success({
            "user_id": user.id,
            "username": user.username,
            "title_id": title.id if title else None,
            "title_info": {"id": title.id, "name": title.name, "icon": title.icon,
                           "bg_color": title.bg_color or DEFAULT_TITLE_BG_COLOR} if title else None,
        })
