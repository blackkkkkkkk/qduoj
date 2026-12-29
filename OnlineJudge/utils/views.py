import os
import re
from django.conf import settings
from account.serializers import ImageUploadForm, FileUploadForm
from account.decorators import admin_role_required
from utils.shortcuts import rand_str
from utils.api import APIView, CSRFExemptAPIView
import logging

logger = logging.getLogger(__name__)


class SimditorImageUploadAPIView(CSRFExemptAPIView):
    request_parsers = ()

    def post(self, request):
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            img = form.cleaned_data["image"]
        else:
            return self.response({
                "success": False,
                "msg": "Upload failed",
                "file_path": ""})

        suffix = os.path.splitext(img.name)[-1].lower()
        if suffix not in [".gif", ".jpg", ".jpeg", ".bmp", ".png"]:
            return self.response({
                "success": False,
                "msg": "Unsupported file format",
                "file_path": ""})
        img_name = rand_str(10) + suffix
        try:
            with open(os.path.join(settings.UPLOAD_DIR, img_name), "wb") as imgFile:
                for chunk in img:
                    imgFile.write(chunk)
        except IOError as e:
            logger.error(e)
            return self.response({
                "success": False,
                "msg": "Upload Error",
                "file_path": ""})
        return self.response({
            "success": True,
            "msg": "Success",
            "file_path": f"{settings.UPLOAD_PREFIX}/{img_name}"})


class UploadedImageDeleteAPIView(APIView):
    """文章编辑器：从正文删除上传图片时，同步删除服务器上的物理文件。"""

    @admin_role_required
    def post(self, request):
        file_path = str(request.data.get("file_path") or "").strip()
        prefix = settings.UPLOAD_PREFIX.rstrip("/") + "/"
        if not file_path.startswith(prefix):
            return self.error("Invalid file path")
        filename = file_path[len(prefix):]
        if "/" in filename or "\\" in filename or not re.match(
                r"^[0-9A-Za-z_-]+\.(png|jpg|jpeg|gif|bmp|webp)$", filename, re.IGNORECASE):
            return self.error("Invalid file path")
        upload_dir = os.path.realpath(settings.UPLOAD_DIR)
        target = os.path.realpath(os.path.join(upload_dir, filename))
        if os.path.dirname(target) != upload_dir:
            return self.error("Invalid file path")
        deleted = False
        if os.path.isfile(target):
            try:
                os.remove(target)
                deleted = True
            except OSError:
                return self.error("Failed to delete image")
        return self.success({"deleted": deleted, "file_path": file_path})


class SimditorFileUploadAPIView(CSRFExemptAPIView):
    request_parsers = ()

    def post(self, request):
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data["file"]
        else:
            return self.response({
                "success": False,
                "msg": "Upload failed"
            })

        suffix = os.path.splitext(file.name)[-1].lower()
        # 安全白名单：禁止上传可执行/可被浏览器执行的文件（html/js/svg 等），防止存储型 XSS
        safe_suffixes = [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".pdf", ".zip", ".rar",
                         ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv"]
        if suffix not in safe_suffixes:
            return self.response({
                "success": False,
                "msg": "Unsupported file format"})
        file_name = rand_str(10) + suffix
        try:
            with open(os.path.join(settings.UPLOAD_DIR, file_name), "wb") as f:
                for chunk in file:
                    f.write(chunk)
        except IOError as e:
            logger.error(e)
            return self.response({
                "success": False,
                "msg": "Upload Error"})
        return self.response({
            "success": True,
            "msg": "Success",
            "file_path": f"{settings.UPLOAD_PREFIX}/{file_name}",
            "file_name": file.name})
