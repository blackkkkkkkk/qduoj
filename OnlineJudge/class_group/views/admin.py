from django.core.cache import cache
import io
import json
import os
import re
import uuid
import zipfile
import dateutil.parser
from datetime import timedelta

from django.conf import settings
from django.utils.dateparse import parse_datetime
from django.utils.timezone import now

from account.decorators import admin_role_required
from account.notifications import notify_article_public_result
from utils.api import APIView, validate_serializer
from ..article_utils import normalize_article_tags
from ..article_images import (
    archive_article_image_paths,
    cleanup_removed_article_images,
    link_uploaded_images_to_article,
)

from ..models import (BrainGameQuestion,
                           ClassPaper,
                           ClassPaperQuestion,
                           PaperCategory,
                           PaperQuestionType,
                           Article,
                           Exam,
                           ExamPaper,
                           ArticleCategory)
from ..serializers import (PaperListSerializer,
                             PaperQuestionSerializer,
                             PaperCategorySerializer,
                             ImportPaperSerializer,
                             CreatePaperCategorySerializer,
                             EditPaperCategorySerializer,
                             EditAdminPaperSerializer,
                             ArticleListSerializer,
                             ArticleSerializer,
                             ExamListSerializer,
                             ExamSerializer)

QUESTION_TYPE_MAP = {
    "单选": PaperQuestionType.SINGLE,
    "多选": PaperQuestionType.MULTIPLE,
    "判断": PaperQuestionType.JUDGE,
    "填空": PaperQuestionType.FILL,
}


def to_bool(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("true", "1", "t", "yes", "正确", "对")


def text_value(value):
    """兼容 {format, value} 形式的富文本字段，提取纯文本内容。"""
    if isinstance(value, dict):
        value = value.get("value", "")
    return str(value or "")


def normalize_question(item):
    qtype = item.get("question_type") or item.get("type") or PaperQuestionType.SINGLE
    options = []
    for index, opt in enumerate(item.get("options") or []):
        if isinstance(opt, str):
            options.append({"key": chr(65 + index), "text": opt})
        else:
            options.append({"key": opt.get("key") or chr(65 + index),
                            "text": text_value(opt.get("text", ""))})
    answer = item.get("answer")
    if answer is None:
        answer = item.get("answerText", "")
    if qtype == PaperQuestionType.SINGLE:
        matched = re.search(r"[A-H]", str(answer).upper())
        answer = matched.group(0) if matched else ""
    elif qtype == PaperQuestionType.MULTIPLE:
        if isinstance(answer, list):
            answer = [str(value).strip().upper() for value in answer]
        else:
            answer = re.findall(r"[A-H]", str(answer).upper())
    elif qtype == PaperQuestionType.JUDGE:
        answer = to_bool(answer)
    elif qtype == PaperQuestionType.FILL:
        if not isinstance(answer, list):
            answer = re.split(r"[;；]", str(answer))
        answer = [str(value).strip() for value in answer]
    try:
        score = int(item.get("score") or 5)
    except (TypeError, ValueError):
        score = 5
    return {
        "question_type": qtype,
        "content": text_value(item.get("content")),
        "options": options,
        "answer": answer,
        "score": max(1, min(1000, score)),
        "analysis": text_value(item.get("analysis")),
    }


def parse_text_questions(text):
    questions = []
    current = None

    def flush():
        nonlocal current
        if current and current["content"].strip():
            questions.append(normalize_question(current))
        current = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            continue
        matched = re.match(r"^\[(单选|多选|判断|填空)题?\]\s*(.*)$", stripped)
        if matched:
            flush()
            current = {
                "question_type": QUESTION_TYPE_MAP[matched.group(1)],
                "content": matched.group(2).strip(),
                "options": [],
                "answer": "",
                "score": 5,
                "analysis": "",
            }
            continue
        if not current:
            continue
        matched = re.match(r"^([A-H])\s*[.、．:：]\s*(.+)$", stripped)
        if matched and current["question_type"] in (PaperQuestionType.SINGLE,
                                                   PaperQuestionType.MULTIPLE):
            current["options"].append({"key": matched.group(1), "text": matched.group(2).strip()})
            continue
        matched = re.match(r"^答案\s*[：:]\s*(.*)$", stripped)
        if matched:
            current["answer"] = matched.group(1).strip()
            continue
        matched = re.match(r"^分值\s*[：:]\s*(\d+)", stripped)
        if matched:
            current["score"] = int(matched.group(1))
            continue
        matched = re.match(r"^解析\s*[：:]\s*(.*)$", stripped)
        if matched:
            current["analysis"] = matched.group(1).strip()
            continue
        current["content"] += ("\n" if current["content"] else "") + line
    flush()
    return questions


def parse_questions(content):
    text = (content or "").strip()
    if not text:
        return []
    if text[0] in "[{":
        try:
            data = json.loads(text)
            if not isinstance(data, list):
                data = data.get("questions", [])
            return [normalize_question(item) for item in data]
        except (ValueError, TypeError):
            pass
    return parse_text_questions(text)


def parse_dt(value):
    if not value:
        return None
    if hasattr(value, "isoformat"):
        return value
    return parse_datetime(value)


class PaperCategoryAPI(APIView):
    @admin_role_required
    def get(self, request):
        categories = PaperCategory.objects.all()
        return self.success(PaperCategorySerializer(categories, many=True).data)

    @admin_role_required
    @validate_serializer(CreatePaperCategorySerializer)
    def post(self, request):
        data = request.data
        category = PaperCategory.objects.create(name=data["name"],
                                                order_index=data.get("order_index", 0))
        return self.success(PaperCategorySerializer(category).data)

    @admin_role_required
    @validate_serializer(EditPaperCategorySerializer)
    def put(self, request):
        data = request.data
        category = PaperCategory.objects.filter(id=data["id"]).first()
        if not category:
            return self.error("Category does not exist")
        category.name = data["name"]
        category.order_index = data.get("order_index", category.order_index)
        category.save()
        return self.success(PaperCategorySerializer(category).data)

    @admin_role_required
    def delete(self, request):
        category = PaperCategory.objects.filter(id=request.GET.get("id")).first()
        if not category:
            return self.error("Category does not exist")
        category.delete()
        cache.delete_pattern("article_categories:*")
        return self.success()


class AdminPaperAPI(APIView):
    @admin_role_required
    def get(self, request):
        paper_id = request.GET.get("id")
        if paper_id:
            paper = ClassPaper.objects.filter(id=paper_id, class_info__isnull=True).first()
            if not paper:
                return self.error("Paper does not exist")
            data = PaperListSerializer(paper).data
            data["questions"] = PaperQuestionSerializer(paper.questions.all(), many=True).data
            return self.success(data)
        papers = ClassPaper.objects.filter(class_info__isnull=True).select_related(
            "created_by", "category")
        keyword = request.GET.get("keyword")
        if keyword:
            papers = papers.filter(title__icontains=keyword)
        category_id = request.GET.get("category_id")
        if category_id:
            papers = papers.filter(category_id=category_id)
        try:
            limit = min(max(int(request.GET.get("limit", "20")), 1), 100)
            offset = max(int(request.GET.get("offset", "0")), 0)
        except ValueError:
            limit, offset = 20, 0
        return self.success({
            "results": PaperListSerializer(papers[offset:offset + limit], many=True).data,
            "total": papers.count(),
        })

    @admin_role_required
    @validate_serializer(ImportPaperSerializer)
    def post(self, request):
        data = request.data
        questions = parse_questions(data["content"])
        if not questions:
            return self.error("没有解析到题目，请检查导入内容格式")
        category = None
        if data.get("category_id"):
            category = PaperCategory.objects.filter(id=data["category_id"]).first()
        paper = ClassPaper.objects.create(
            class_info=None,
            category=category,
            title=data["title"],
            description=data.get("description") or "",
            start_time=now() - timedelta(days=1),
            end_time=None,
            visible=True,
            created_by=request.user)
        for index, item in enumerate(questions):
            ClassPaperQuestion.objects.create(paper=paper, order_index=index, **item)
        result = PaperListSerializer(paper).data
        result["questions"] = PaperQuestionSerializer(paper.questions.all(), many=True).data
        return self.success(result)

    @admin_role_required
    @validate_serializer(EditAdminPaperSerializer)
    def put(self, request):
        data = request.data
        paper = ClassPaper.objects.filter(id=data["id"], class_info__isnull=True).first()
        if not paper:
            return self.error("Paper does not exist")
        paper.title = data["title"]
        paper.description = data.get("description") or ""
        paper.category = PaperCategory.objects.filter(id=data["category_id"]).first() \
            if data.get("category_id") else None
        if data.get("start_time"):
            paper.start_time = parse_dt(data["start_time"])
        paper.end_time = parse_dt(data.get("end_time"))
        paper.duration = data.get("duration") or 0
        paper.visible = data.get("visible", paper.visible)
        paper.save()
        return self.success(PaperListSerializer(paper).data)

    @admin_role_required
    def delete(self, request):
        paper = ClassPaper.objects.filter(
            id=request.GET.get("id"), class_info__isnull=True).first()
        if not paper:
            return self.error("Paper does not exist")
        paper.delete()
        return self.success()

class AdminPaperQuestionAPI(APIView):
    """后台试卷题目管理：新增 / 修改 / 删除（仅全局试卷）。"""

    @admin_role_required
    def post(self, request):
        data = request.data
        paper = ClassPaper.objects.filter(id=data.get("paper_id"),
                                          class_info__isnull=True).first()
        if not paper:
            return self.error("Paper does not exist")
        payload = data.get("question") or data
        item = normalize_question(payload)
        question = ClassPaperQuestion.objects.create(
            paper=paper, order_index=paper.questions.count(), **item)
        return self.success(PaperQuestionSerializer(question).data)

    @admin_role_required
    def put(self, request):
        data = request.data
        question = ClassPaperQuestion.objects.select_related("paper").filter(
            id=data.get("id")).first()
        if not question or question.paper.class_info_id is not None:
            return self.error("Question does not exist")
        payload = data.get("question") or data
        item = normalize_question(payload)
        for key, value in item.items():
            setattr(question, key, value)
        question.save()
        return self.success(PaperQuestionSerializer(question).data)

    @admin_role_required
    def delete(self, request):
        question = ClassPaperQuestion.objects.select_related("paper").filter(
            id=request.GET.get("id")).first()
        if not question or question.paper.class_info_id is not None:
            return self.error("Question does not exist")
        question.delete()
        return self.success()


class AdminPaperZipImportAPI(APIView):
    """试卷 zip 导入：zip 内含题目 JSON（questions.json）与 images/ 图片目录。

    题目中通过相对路径（images/xxx.png）引用图片，导入时图片会保存到
    {DATA_DIR}/public/paper_images/<uuid>/ 并改写为可访问 URL。
    """

    # multipart 请求由 Django 解析 POST/FILES，跳过 JSON body 解析
    request_parsers = ()

    @admin_role_required
    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return self.error("Please upload a zip file")
        try:
            archive = zipfile.ZipFile(io.BytesIO(upload.read()))
        except zipfile.BadZipFile:
            return self.error("Invalid zip file")
        entries = [name for name in archive.namelist() if not name.endswith("/")]
        json_name = None
        for name in entries:
            if name.lower().endswith(".json"):
                json_name = name
                break
        if not json_name:
            return self.error("zip 中缺少题目 JSON 文件（如 questions.json）")
        try:
            raw_text = archive.read(json_name).decode("utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            return self.error("无法读取题目 JSON 文件")

        image_dir_name = uuid.uuid4().hex
        image_dir = os.path.join(settings.DATA_DIR, "public", "paper_images", image_dir_name)
        os.makedirs(image_dir, exist_ok=True)
        url_prefix = "/public/paper_images/" + image_dir_name + "/"
        image_exts = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp")
        image_count = 0
        for name in entries:
            if name.lower().endswith(image_exts):
                filename = os.path.basename(name) or ("image_%d" % image_count)
                with open(os.path.join(image_dir, filename), "wb") as image_file:
                    image_file.write(archive.read(name))
                image_count += 1
        # 将 JSON 中相对图片路径（images/xxx.png）改写为可访问地址
        raw_text = re.sub(r"(?i)images/", url_prefix, raw_text)
        try:
            data = json.loads(raw_text)
        except ValueError:
            return self.error("题目 JSON 格式错误")
        questions = data.get("questions") if isinstance(data, dict) else data
        if not isinstance(questions, list) or not questions:
            return self.error('没有解析到题目（应为题目数组或 {"questions": [...]}）')
        items = [normalize_question(item) for item in questions]

        title = request.POST.get("title") or os.path.splitext(
            os.path.basename(upload.name))[0]
        description = request.POST.get("description") or ""
        category_id = request.POST.get("category_id") or None
        category = PaperCategory.objects.filter(id=category_id).first() if category_id else None
        paper = ClassPaper.objects.create(
            class_info=None,
            category=category,
            title=title,
            description=description,
            start_time=now() - timedelta(days=1),
            end_time=None,
            visible=True,
            created_by=request.user)
        for index, item in enumerate(items):
            ClassPaperQuestion.objects.create(paper=paper, order_index=index, **item)
        result = PaperListSerializer(paper).data
        result["questions"] = PaperQuestionSerializer(paper.questions.all(), many=True).data
        result["image_count"] = image_count
        return self.success(result)


class BrainGameImportAPI(APIView):
    """导入脑强王者题目（支持单选/多选）。"""

    @admin_role_required
    def post(self, request):
        items = request.data.get("questions") if isinstance(request.data, dict) else request.data
        if not isinstance(items, list):
            return self.error("questions must be a list")
        created = 0
        skipped = 0
        import json as _json
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                continue
            content = str(item.get("q") or item.get("content") or "").strip()
            options = item.get("o") or item.get("options") or []
            if not content or not isinstance(options, list) or not options:
                skipped += 1
                continue
            qtype = item.get("type") or item.get("question_type") or "single"
            if qtype not in ("single", "multiple"):
                qtype = "single"
            raw_answer = item.get("a", item.get("answer", []))
            if isinstance(raw_answer, int):
                answers = [raw_answer]
            elif isinstance(raw_answer, list):
                answers = []
                for value in raw_answer:
                    try:
                        answers.append(int(value))
                    except (TypeError, ValueError):
                        continue
            else:
                answers = []
            answer_map = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4, "F": 5}
            answers = [a for a in answers if 0 <= a < len(options)]
            if not answers and isinstance(raw_answer, str):
                letters = [c for c in raw_answer.upper() if c in answer_map]
                answers = [answer_map[c] for c in letters if answer_map[c] < len(options)]
            if not answers:
                skipped += 1
                continue
            if len(answers) > 1:
                qtype = "multiple"
            options_sig = _json.dumps(options, ensure_ascii=False, sort_keys=True)
            answer_sig = _json.dumps(answers)
            duplicate = False
            for old in BrainGameQuestion.objects.filter(content=content).only("options", "answer"):
                if (_json.dumps(old.options, ensure_ascii=False, sort_keys=True) == options_sig
                        and _json.dumps(old.answer) == answer_sig):
                    duplicate = True
                    break
            if duplicate:
                skipped += 1
                continue
            BrainGameQuestion.objects.create(
                question_type=qtype, content=content, options=options,
                answer=answers, category=str(item.get("cat") or ""),
                difficulty=str(item.get("d") or "简单"),
                tip=str(item.get("tip") or ""), order_index=index)
            created += 1
        return self.success({"created": created, "skipped": skipped})


class BrainGameClearAPI(APIView):
    """清空脑强王者题库（仅超级管理员）。"""

    @admin_role_required
    def post(self, request):
        if not request.user.is_super_admin():
            return self.error("No permission")
        deleted, _ = BrainGameQuestion.objects.all().delete()
        return self.success({"deleted": deleted})


class AdminArticleAPI(APIView):
    """文章管理（管理员/教师）。"""

    @admin_role_required
    def get(self, request):
        articles = Article.objects.all()
        public_request = request.GET.get("public_request")
        if public_request:
            articles = articles.filter(public_request_status=public_request)
        article_id = request.GET.get("id")
        if article_id:
            article = articles.filter(id=article_id).first()
            if not article:
                return self.error("Article does not exist")
            return self.success(ArticleSerializer(article).data)
        return self.success(self.paginate_data(request, articles, ArticleListSerializer))

    @admin_role_required
    def post(self, request):
        data = request.data
        title = str(data.get("title") or "").strip()
        if not title:
            return self.error("Title is required")
        from django.core.cache import cache
        cache.delete_pattern("article_list:*")
        tags = normalize_article_tags(data.get("tags"), data.get("category") or "公告")
        article = Article.objects.create(
            title=title,
            content=str(data.get("content") or ""),
            category=tags[0],
            tags=tags,
            created_by=request.user,
            visible=bool(data.get("visible", True)),
            pinned=bool(data.get("pinned", False)))
        return self.success({"id": article.id})

    @admin_role_required
    def put(self, request):
        article = Article.objects.filter(id=request.data.get("id")).first()
        if not article:
            return self.error("Article does not exist")
        old_image_paths = archive_article_image_paths(article)
        if request.user.is_admin():
            pass
        for field in ("title", "content", "visible", "pinned"):
            if field in request.data:
                setattr(article, field, request.data[field])
        if "tags" in request.data or "category" in request.data:
            tags = normalize_article_tags(request.data.get("tags"), request.data.get("category") or article.category or "公告")
            article.tags = tags
            article.category = tags[0]
        if "visible" in request.data and bool(request.data["visible"]) and article.public_request_status == "pending":
            article.public_request_status = "approved"
            article.public_review_time = now()
        article.save()
        link_uploaded_images_to_article(article)
        cleanup_removed_article_images(old_image_paths, article)
        cache.delete_pattern("article_list:*")
        return self.success()

    @admin_role_required
    def delete(self, request):
        article = Article.objects.filter(id=request.GET.get("id")).first()
        if not article:
            return self.error("Article does not exist")
        article.delete()
        cache.delete_pattern("article_list:*")
        return self.success()


class AdminArticlePublicReviewAPI(APIView):
    """管理员审核学生笔记的公开申请：通过后笔记变为公开，拒绝则保持仅自己可见。"""

    @admin_role_required
    def post(self, request):
        article = Article.objects.filter(id=request.data.get("id")).first()
        if not article:
            return self.error("Article does not exist")
        if article.public_request_status != "pending":
            return self.error("该笔记没有待审核的公开申请")
        action = request.data.get("action")
        if action == "approve":
            article.visible = True
            article.public_request_status = "approved"
            article.public_reject_reason = ""
        elif action == "reject":
            reason = str(request.data.get("reason") or "").strip()
            if not reason:
                return self.error("拒绝公开申请时请填写拒绝原因")
            if len(reason) > 500:
                return self.error("拒绝原因不能超过 500 个字")
            article.visible = False
            article.public_request_status = "rejected"
            article.public_reject_reason = reason
        else:
            return self.error("Invalid action")
        article.public_review_time = now()
        article.save(update_fields=["visible", "public_request_status", "public_review_time", "public_reject_reason"])
        try:
            notify_article_public_result(article, action == "approve")
        except Exception:
            pass
        cache.delete_pattern("article_list:*")
        return self.success({
            "id": article.id,
            "visible": article.visible,
            "public_request_status": article.public_request_status,
            "public_reject_reason": article.public_reject_reason,
        })


class AdminExamAPI(APIView):
    """考试管理（管理员/教师）。"""

    @admin_role_required
    def get(self, request):
        exam_id = request.GET.get("id")
        if exam_id:
            exam = Exam.objects.filter(id=exam_id).first()
            if not exam:
                return self.error("Exam does not exist")
            data = ExamSerializer(exam).data
            data["paper_ids"] = [link.paper_id for link in exam.exam_papers.all()]
            return self.success(data)
        exams = Exam.objects.all()
        return self.success(self.paginate_data(request, exams, ExamListSerializer))

    @admin_role_required
    def post(self, request):
        data = request.data
        try:
            start = dateutil.parser.parse(data["start_time"])
            end = dateutil.parser.parse(data["end_time"])
        except (KeyError, ValueError, TypeError):
            return self.error("Invalid time")
        if end <= start:
            return self.error("End time must be later than start time")
        exam = Exam.objects.create(
            title=str(data.get("title") or "考试"),
            description=str(data.get("description") or ""),
            start_time=start, end_time=end,
            duration=int(data.get("duration") or 0),
            visible=bool(data.get("visible", True)),
            created_by=request.user)
        for index, paper_id in enumerate(data.get("paper_ids") or []):
            ExamPaper.objects.get_or_create(
                exam=exam, paper_id=paper_id,
                defaults={"order_index": index})
        return self.success({"id": exam.id})

    @admin_role_required
    def put(self, request):
        data = request.data
        exam = Exam.objects.filter(id=data.get("id")).first()
        if not exam:
            return self.error("Exam does not exist")
        for field in ("title", "description", "duration", "visible"):
            if field in data:
                setattr(exam, field, data[field])
        if data.get("start_time"):
            exam.start_time = dateutil.parser.parse(data["start_time"])
        if data.get("end_time"):
            exam.end_time = dateutil.parser.parse(data["end_time"])
        exam.save()
        if "paper_ids" in data:
            exam.exam_papers.all().delete()
            for index, paper_id in enumerate(data.get("paper_ids") or []):
                ExamPaper.objects.create(exam=exam, paper_id=paper_id, order_index=index)
        return self.success()

    @admin_role_required
    def delete(self, request):
        exam = Exam.objects.filter(id=request.GET.get("id")).first()
        if not exam:
            return self.error("Exam does not exist")
        exam.delete()
        return self.success()


class ArticleCategoryAPI(APIView):
    """文章分类管理（管理员/教师）。"""

    @admin_role_required
    def get(self, request):
        categories = ArticleCategory.objects.all()
        return self.success([{"id": item.id, "name": item.name} for item in categories])

    @admin_role_required
    def post(self, request):
        name = str(request.data.get("name") or "").strip()
        if not name:
            return self.error("Name is required")
        if ArticleCategory.objects.filter(name=name).exists():
            return self.error("分类已存在")
        category = ArticleCategory.objects.create(
            name=name, order_index=ArticleCategory.objects.count())
        cache.delete_pattern("article_categories:*")
        return self.success({"id": category.id})

    @admin_role_required
    def delete(self, request):
        category = ArticleCategory.objects.filter(id=request.GET.get("id")).first()
        if not category:
            return self.error("Category does not exist")
        category.delete()
        return self.success()
