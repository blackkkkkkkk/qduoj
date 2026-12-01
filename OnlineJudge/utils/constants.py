class Choices:
    @classmethod
    def choices(cls):
        d = cls.__dict__
        return [d[item] for item in d.keys() if not item.startswith("__")]


class ContestType:
    PUBLIC_CONTEST = "Public"
    PASSWORD_PROTECTED_CONTEST = "Password Protected"


class ContestStatus:
    CONTEST_NOT_START = "1"
    CONTEST_ENDED = "-1"
    CONTEST_UNDERWAY = "0"


class ContestRuleType(Choices):
    ACM = "ACM"
    OI = "OI"


class CacheKey:
    waiting_queue = "waiting_queue"
    contest_rank_cache = "contest_rank_cache"
    website_config = "website_config"


class Difficulty(Choices):
    # 兼容旧数据
    LOW = "Low"
    MID = "Mid"
    HIGH = "High"
    # 洛谷难度梯度
    ENTRY = "入门"
    POPULAR_MINUS = "普及-"
    POPULAR = "普及"
    POPULAR_PLUS = "普及+"
    IMPROVE = "提高"
    IMPROVE_PLUS = "提高+"
    PROVINCIAL_MINUS = "省选-"
    PROVINCIAL = "省选"
    NOI_MINUS = "NOI-"
    NOI = "NOI"
    NOI_PLUS = "NOI+"


CONTEST_PASSWORD_SESSION_KEY = "contest_password"
