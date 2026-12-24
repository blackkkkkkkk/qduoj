# -*- coding: utf-8 -*-
"""提交详情页的 AI 错误诊断服务。

支持通过环境变量接入任意 OpenAI 兼容的 /chat/completions 接口：
    AI_API_BASE  例如 https://api.deepseek.com/v1
    AI_API_KEY   API Key
    AI_MODEL_MAX / AI_MODEL_PRO / AI_MODEL_MAX_PLUS / AI_MODEL_CODER_PLUS / AI_MODEL_DEEP_SEEK_V4PRO
未配置 AI_API_KEY 时，使用本地规则分析生成结构化的错误诊断，保证功能可用。
"""
import os
import re

import requests

AI_MODELS = [
    {"name": "Max", "cost": 5, "env": "AI_MODEL_MAX", "default_model": "deepseek-reasoner"},
    {"name": "Pro", "cost": 1, "env": "AI_MODEL_PRO", "default_model": "deepseek-chat"},
    {"name": "Max_plus", "cost": 6, "env": "AI_MODEL_MAX_PLUS", "default_model": "deepseek-reasoner"},
    {"name": "Coder_plus", "cost": 8, "env": "AI_MODEL_CODER_PLUS", "default_model": "deepseek-chat"},
    {"name": "Deep_seek_v4pro", "cost": 10, "env": "AI_MODEL_DEEP_SEEK_V4PRO", "default_model": "deepseek-reasoner"},
]
MODEL_MAP = {item["name"]: item for item in AI_MODELS}
THINKING_MULTIPLIER = 1.5
FEEDBACK_CHOICES = ("思路正确", "思路错误", "无法判断")

VERDICT_NAMES = {
    -2: "Compile Error（编译错误）",
    -1: "Wrong Answer（答案错误）",
    0: "Accepted（通过）",
    1: "Time Limit Exceeded（超时）",
    2: "Time Limit Exceeded（超时）",
    3: "Memory Limit Exceeded（超出内存）",
    4: "Runtime Error（运行错误）",
    5: "System Error（系统错误）",
    6: "Pending（等待判题）",
    7: "Judging（判题中）",
    8: "Partially Accepted（部分通过）",
}

SYSTEM_PROMPT = (
    "你是一名资深的信息学奥林匹克竞赛（OI）教练。请根据题目信息、学生的提交代码、判题结果和失败的测试点，"
    "用中文分析学生代码的错误原因，并给出可执行的修改建议。请使用 Markdown 输出，结构固定为：\n"
    "1. 错误诊断：（指出根本原因，尽量引用具体代码行或变量）\n"
    "2. 是否可最小修复：（是/否，并说明理由）\n"
    "3. 改动点：（用无序列表列出具体要改的地方）\n"
    "4. 修订后代码：（必须给出修正后的完整可编译代码，使用代码块；保留原代码结构，"
    "不得省略、不得用“...”或注释代替任何代码，必须完整输出全部代码）\n"
    "回答要准确、具体，不要编造题目中不存在的信息；请始终用中文回答和推理。"
)


def get_model_config(model_name):
    return MODEL_MAP.get(model_name) or MODEL_MAP["Pro"]


def get_cost(model_name, thinking=False):
    cfg = get_model_config(model_name)
    cost = float(cfg["cost"])
    if thinking:
        cost *= THINKING_MULTIPLIER
    return round(cost, 2)


def _strip_html(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _truncate(text, limit):
    text = text or ""
    if len(text) <= limit:
        return text
    return text[:limit] + "\n...(内容过长，已截断)"


def _failed_cases(submission):
    info = submission.info or {}
    rows = info.get("data") or []
    failed = []
    if isinstance(rows, list):
        for row in rows:
            if not isinstance(row, dict):
                continue
            result = row.get("result")
            if result is not None and result != 0:
                failed.append({
                    "test_case": row.get("test_case"),
                    "result": VERDICT_NAMES.get(result, str(result)),
                    "time": row.get("cpu_time"),
                    "memory": row.get("memory"),
                })
    return failed


def _auto_fix_code(code, result):
    """本地规则能确定修复的极少数简单情况（如 main 直接返回非零导致 RE）。"""
    if not code:
        return code
    fixed = code
    if result in (4, 5):
        # int main(){return 607;} 这类只有一句非零 return 的程序会以非零退出码结束，判为 RE
        m = re.fullmatch(r"\s*int\s+main\s*\(\s*\)\s*\{\s*return\s+[1-9]\d*\s*;\s*\}\s*", fixed)
        if m:
            fixed = "int main(){return 0;}"
    return fixed


def build_prompt(submission, feedback=""):
    problem = submission.problem
    result = submission.result
    stat = submission.statistic_info or {}
    lines = [
        "【题目】%s（%s）" % (problem.title, problem._id),
        "时间限制：%sms，内存限制：%sMB" % (problem.time_limit, problem.memory_limit),
        "【题目描述】\n%s" % _truncate(_strip_html(problem.description), 3500),
        "【输入格式】\n%s" % _truncate(_strip_html(problem.input_description), 1200),
        "【输出格式】\n%s" % _truncate(_strip_html(problem.output_description), 1200),
    ]
    hint = _strip_html(getattr(problem, "hint", "") or "")
    if hint:
        lines.append("【提示】\n%s" % _truncate(hint, 1200))
    lines.append("【提交信息】")
    lines.append("语言：%s" % submission.language)
    lines.append("判题结果：%s" % VERDICT_NAMES.get(result, str(result)))
    if stat.get("time_cost") is not None:
        lines.append("用时：%s ms" % stat.get("time_cost"))
    if stat.get("memory_cost") is not None:
        lines.append("内存：%s KB" % stat.get("memory_cost"))
    err_info = stat.get("err_info") or ""
    if err_info:
        lines.append("判题机错误信息：\n%s" % _truncate(str(err_info), 2000))
    failed = _failed_cases(submission)
    if failed:
        lines.append("未通过的测试点：%s" % str(failed[:20]))
    if feedback:
        lines.append("学生自评：%s" % feedback)
    lines.append("【学生代码】\n```%s\n%s\n```" % (submission.language, submission.code or ""))
    return "\n".join(lines)


def _call_remote(submission, model_name, thinking, feedback="", api_key=None):
    api_key = (api_key or os.environ.get("AI_API_KEY") or "").strip()
    if not api_key:
        return None
    # 仅支持 DeepSeek 官方 API：关闭思考使用 deepseek-chat，开启思考使用 deepseek-reasoner
    base = "https://api.deepseek.com/v1"
    api_model = "deepseek-reasoner" if thinking else "deepseek-chat"
    system = SYSTEM_PROMPT
    if thinking:
        system += "\n请用中文进行深入、严谨的推理分析，再用中文给出最终结论。"
    payload = {
        "model": api_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": build_prompt(submission, feedback)},
        ],
        "temperature": 0.2,
        "max_tokens": 32768 if thinking else 8192,
    }
    resp = requests.post(base + "/chat/completions", json=payload, timeout=150,
                         headers={"Authorization": "Bearer " + api_key,
                                  "Content-Type": "application/json"})
    resp.raise_for_status()
    data = resp.json()
    content = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    if not content.strip():
        raise ValueError("empty AI response")
    return content.strip()


def _local_fallback(submission, model_name, thinking, feedback=""):
    """未配置大模型 API 时的本地规则分析。"""
    problem = submission.problem
    code = submission.code or ""
    result = submission.result
    stat = submission.statistic_info or {}
    verdict = VERDICT_NAMES.get(result, str(result))
    time_cost = stat.get("time_cost")
    memory_cost = stat.get("memory_cost")
    err_info = stat.get("err_info") or ""
    lines = ["> 本地规则分析（请教师先在「我的设置 → AI 模型」中配置 DeepSeek API Key，即可使用大模型进行深度诊断）", ""]

    if result == 0:
        lines.append("1. 错误诊断：本次提交结果为 **%s**，代码已通过全部测试点，无需排查错误。" % verdict)
        lines.append("")
        lines.append("2. 是否可最小修复：无需修改。")
        lines.append("")
        lines.append("3. 改动点：\n- 无。")
        lines.append("")
        lines.append("4. 修订后代码：本次提交已通过，无需修改。完整代码如下：\n```%s\n%s\n```" % (submission.language, code))
        return "\n".join(lines)

    if result == -2:
        diag = "本次提交**编译失败**：编译器未生成可执行文件，请根据编译错误信息修改语法或类型问题。"
        tips = ["检查括号、分号、变量名拼写与头文件是否正确",
                "检查数组/变量类型是否匹配（如 long long 与 int 混用）"]
        if err_info:
            diag += "\n\n编译错误信息：\n```\n%s\n```" % _truncate(str(err_info), 1500)
    elif result in (1, 2):
        diag = "本次提交结果为 **%s**（用时 %s ms，题目限制 %s ms）。程序在部分测试点上运行超时，说明时间复杂度或常数过大。" % (
            verdict, time_cost if time_cost is not None else "-", problem.time_limit)
        tips = ["检查是否存在多层嵌套循环，估算最坏数据规模下的运算次数",
                "必要时改用更低复杂度的算法（如二分、前缀和、记忆化、贪心等）",
                "减少不必要的重复计算，避免在循环内做高开销操作"]
    elif result == 3:
        diag = "本次提交结果为 **%s**（内存 %s KB，题目限制 %s MB）。程序使用的内存超过限制，通常是数组/容器开得过大或存在内存泄漏。" % (
            verdict, memory_cost if memory_cost is not None else "-", problem.memory_limit)
        tips = ["检查数组、vector、map 等容器的大小是否明显超过约束",
                "优先使用更省内存的数据结构，或及时释放不再使用的内存"]
    elif result == 4:
        diag = "本次提交结果为 **%s**。程序运行期间发生异常退出，常见原因是数组越界、访问空指针、除以零或递归栈溢出。" % verdict
        if err_info:
            diag += "\n\n错误信息：\n```\n%s\n```" % _truncate(str(err_info), 800)
        tips = ["检查数组大小是否足够，下标是否越界（尤其注意 0/1 下标与边界 +1）",
                "检查除数为 0 的情况与输入是否成功读取",
                "递归深度较大时考虑改为迭代或增大栈空间（需谨慎）"]
    else:
        diag = "本次提交结果为 **%s**。请重点检查边界条件、数据类型溢出、输出格式以及多组数据之间的变量初始化/清空。" % verdict
        tips = ["检查 n=1、全相等、最大值/最小值等边界情况",
                "检查 int 是否可能溢出，必要时改用 long long 或高精度",
                "检查输出格式（空格、换行、保留小数位数）是否与题面一致",
                "多组数据时注意清空上一组数据留下的状态"]

    # 根据代码特征补充建议
    if ("cin" in code or "cout" in code) and "sync_with_stdio" not in code:
        tips.append("检测到 cin/cout，建议在 main 开头添加 `ios::sync_with_stdio(false); cin.tie(nullptr);` 加速输入输出")
    if re.search(r"\bfor\s*\(", code) and ("while" in code or code.count("for") >= 2):
        tips.append("代码中存在多个循环，请确认最坏情况下的时间复杂度是否可以通过本题")
    if result == -1 and re.search(r"\bint\b", code):
        tips.append("检查使用 int 的计算是否可能超过 2×10^9，必要时改用 long long")

    # 去重
    seen = set()
    uniq_tips = []
    for tip in tips:
        if tip not in seen:
            seen.add(tip)
            uniq_tips.append(tip)

    lines.append("1. 错误诊断：%s" % diag)
    lines.append("")
    lines.append("2. 是否可最小修复：是，可先按下面的改动点逐项排查并尝试最小修改。")
    lines.append("")
    lines.append("3. 改动点：")
    for tip in uniq_tips:
        lines.append("- %s" % tip)
    lines.append("")
    fixed_code = _auto_fix_code(code, result)
    if fixed_code != code:
        lines.append("4. 修订后代码（已针对明显的退出码问题做最小修复，完整代码如下）：\n```%s\n%s\n```" % (submission.language, fixed_code))
    else:
        lines.append("4. 修订后代码：本地规则分析无法自动保证修正算法，请按上述改动点修改。"
                     "以下是你的完整原始代码，便于对照修改：\n```%s\n%s\n```" % (submission.language, code))
    return "\n".join(lines)


def analyze_submission(submission, model_name="Pro", thinking=False, feedback="", api_key=None):
    cfg = get_model_config(model_name)
    if feedback not in FEEDBACK_CHOICES:
        feedback = ""
    source = "local"
    try:
        content = _call_remote(submission, cfg["name"], bool(thinking), feedback, api_key=api_key)
        if content:
            source = "ai"
    except Exception as exc:  # noqa: BLE001
        content = None
        remote_error = str(exc)[:160]
    else:
        remote_error = ""
    if not content:
        content = _local_fallback(submission, cfg["name"], bool(thinking), feedback)
        if remote_error:
            content = "> AI 服务调用失败：%s；以下为本地规则分析结果。\n\n%s" % (remote_error, content)
    return {
        "content": content,
        "source": source,
        "model": cfg["name"],
        "thinking": bool(thinking),
        "feedback": feedback,
        "cost": get_cost(cfg["name"], bool(thinking)),
    }
