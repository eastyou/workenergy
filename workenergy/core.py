# -*- coding: utf-8 -*-
"""功、功率与机械能：计算函数、内置知识数据与 HTML 渲染。

功 W = F × s（单位 J），功率 P = W / t（单位 W）；
动能、重力势能、弹性势能与机械能的定义、影响因素与例子；
动能与势能相互转化场景；四选一题库；A4 练习纸与演示页渲染。
"""

import html
import math
import random
from dataclasses import dataclass
from typing import Any, List, Sequence, Tuple

# ---------- 边界常量 ----------

FORCE_UPPER = 1e6   # 力 F：0 < F <= 1e6（N）
DISTANCE_UPPER = 1e4  # 距离 s：0 < s <= 1e4（m）
WORK_UPPER = 1e9    # 功 W：0 < W <= 1e9（J）
TIME_UPPER = 1e6    # 时间 t：0 < t <= 1e6（s）


# ---------- 数据模型 ----------

@dataclass
class EnergyType:
    """一种能量形式的知识条目。"""

    name: str
    definition: str
    factor: str
    example: str


@dataclass
class QuizItem:
    """一道四选一选择题。"""

    question: str
    options: List[str]
    answer: str
    answer_index: int


@dataclass
class Question:
    """练习纸上的一道题。"""

    qtype: str
    stem: str
    answer: str


# ---------- 内置知识 ----------

ENERGY_TYPES: List[EnergyType] = [
    EnergyType(
        name="动能",
        definition="物体由于运动而具有的能叫做动能。",
        factor="物体的质量越大、速度越大，动能就越大。",
        example="飞行的子弹、奔跑的人、流动的水都具有动能。",
    ),
    EnergyType(
        name="重力势能",
        definition="物体由于被举高而具有的能叫做重力势能，Ep = m × g × h。",
        factor="物体的质量越大、被举得越高，重力势能就越大。",
        example="山顶的巨石、高处的水、书架上的书都具有重力势能。",
    ),
    EnergyType(
        name="弹性势能",
        definition="物体由于发生弹性形变而具有的能叫做弹性势能。",
        factor="物体的弹性形变程度越大，弹性势能就越大。",
        example="被压缩的弹簧、拉开的弓、压紧的蹦床都具有弹性势能。",
    ),
    EnergyType(
        name="机械能",
        definition="动能与势能的总和叫做机械能，机械能 = 动能 + 重力势能 + 弹性势能。",
        factor="在只有动能与势能相互转化时，机械能保持不变（机械能守恒）。",
        example="自由下落、过山车、单摆等运动中动能与势能相互转化。",
    ),
]

CONVERT_SCENARIOS: List[Tuple[str, str]] = [
    ("自由下落", "物体从高处自由下落时，高度减小、速度增大：重力势能转化为动能；忽略空气阻力时机械能守恒。"),
    ("过山车", "过山车从高处滑下时，重力势能转化为动能，速度越来越快；冲上高处时，动能转化为重力势能，速度减慢。"),
    ("单摆", "单摆从最高点摆向最低点时，重力势能转化为动能，速度增大；从最低点摆向最高点时，动能转化为重力势能，速度减小。"),
    ("弹跳球", "球落地时先发生形变，动能转化为弹性势能；随后恢复形变，弹性势能转化为动能，球被弹起。"),
    ("上抛", "物体向上抛出后速度减小、高度增大：动能转化为重力势能；下落时则相反，重力势能转化为动能。"),
    ("滑雪", "滑雪运动员从坡顶滑下时，重力势能转化为动能，速度越来越快；滑上斜坡时，动能转化为重力势能，速度减慢。"),
]

FORMULA_CARDS: List[Tuple[str, str, str, str]] = [
    ("功", "W = F × s", "焦耳（J）", "力与沿力方向移动距离的乘积"),
    ("功率", "P = W / t", "瓦特（W）", "单位时间内做功的多少"),
    ("重力势能", "Ep = m × g × h", "焦耳（J）", "物体被举高而具有的能"),
]


# ---------- 输入校验 ----------

def _fmt_number(value: float) -> str:
    """把上限数值格式化为易读文本。"""
    if value == int(value):
        return str(int(value))
    return str(value)


def _to_positive_float(name: str, value: Any, upper: float) -> float:
    """把外部输入转换为有限正数，失败抛出中文 ValueError。"""
    if isinstance(value, bool):
        raise ValueError("%s 必须为正数，不能是布尔值" % name)
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s 必须是数字，收到：%r" % (name, value))
    if not math.isfinite(number):
        raise ValueError("%s 必须是有限数值，收到：%r" % (name, value))
    if number <= 0:
        raise ValueError("%s 必须大于 0，收到：%s" % (name, number))
    if number > upper:
        raise ValueError("%s 不能超过 %s，收到：%s" % (name, _fmt_number(upper), number))
    return number


def _to_int(name: str, value: Any, low: int, high: int) -> int:
    """把外部输入转换为 [low, high] 范围内的整数，失败抛出中文 ValueError。"""
    if isinstance(value, bool):
        raise ValueError("%s 必须是整数，不能是布尔值" % name)
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError("%s 必须是整数，收到：%r" % (name, value))
    if isinstance(value, float) and not value.is_integer():
        raise ValueError("%s 必须是整数，收到：%s" % (name, value))
    if number < low or number > high:
        raise ValueError("%s 必须在 %d 到 %d 之间，收到：%s" % (name, low, high, number))
    return number


def _to_text(name: str, value: Any) -> str:
    """把外部输入转换为去除首尾空白的非空文本，失败抛出中文 ValueError。"""
    if not isinstance(value, str):
        raise ValueError("%s 必须是文本，收到：%r" % (name, value))
    text = value.strip()
    if not text:
        raise ValueError("%s 不能为空" % name)
    return text


# ---------- 计算 API ----------

def work_done(force: float, distance: float) -> float:
    """计算功 W = F × s，返回焦耳（J）。"""
    f = _to_positive_float("力 F", force, FORCE_UPPER)
    d = _to_positive_float("距离 s", distance, DISTANCE_UPPER)
    w = f * d
    if w > WORK_UPPER:
        raise ValueError(
            "功 W 不能超过 %s J，计算结果为 %s J" % (_fmt_number(WORK_UPPER), w)
        )
    return w


def power(w: float, t: float) -> float:
    """计算功率 P = W / t，返回瓦特（W）。"""
    wv = _to_positive_float("功 W", w, WORK_UPPER)
    tv = _to_positive_float("时间 t", t, TIME_UPPER)
    return wv / tv


def normalize_kind(text: str) -> str:
    """标准化能量形式名称，未知名称抛出中文 ValueError 并列出可选值。"""
    name = _to_text("能量形式", text)
    names = [item.name for item in ENERGY_TYPES]
    if name in names:
        return name
    raise ValueError("未知的能量形式：%s，可选：%s" % (name, "、".join(names)))


def energy_info(kind: str) -> EnergyType:
    """返回指定能量形式的定义、影响因素与例子。"""
    name = normalize_kind(kind)
    for item in ENERGY_TYPES:
        if item.name == name:
            return item
    raise ValueError("未知的能量形式：%s" % name)


def convert_info(scenario: str) -> str:
    """返回指定转化场景的动能势能转化过程说明。"""
    name = _to_text("转化场景", scenario)
    names = [s for s, _ in CONVERT_SCENARIOS]
    if name not in names:
        raise ValueError("未知的转化场景：%s，可选：%s" % (name, "、".join(names)))
    for s, explanation in CONVERT_SCENARIOS:
        if s == name:
            return explanation
    raise ValueError("未知的转化场景：%s" % name)


# ---------- 题库 ----------

QUIZ_BANK: List[Tuple[str, str, List[str]]] = [
    ("功的计算公式是？", "W = F × s", ["P = W / t", "W = m × g × h", "E = F × t"]),
    ("功率的计算公式是？", "P = W / t", ["W = F × s", "P = F × s", "E = m × v"]),
    ("重力势能的计算公式是？", "Ep = m × g × h", ["W = F × s", "E = m × v / 2", "P = W / t"]),
    ("机械能等于？", "动能与势能的总和", ["功与功率的总和", "力与距离的乘积", "质量与速度的乘积"]),
    ("功的单位是？", "焦耳（J）", ["瓦特（W）", "牛顿（N）", "帕斯卡（Pa）"]),
    ("功率的单位是？", "瓦特（W）", ["焦耳（J）", "牛顿（N）", "米（m）"]),
    ("力的单位是？", "牛顿（N）", ["焦耳（J）", "瓦特（W）", "米每秒（m/s）"]),
    ("功 W = F × s 中 s 的单位是？", "米（m）", ["焦耳（J）", "牛顿（N）", "瓦特（W）"]),
    ("物体由于运动而具有的能叫做？", "动能", ["重力势能", "弹性势能", "机械能"]),
    ("物体由于被举高而具有的能叫做？", "重力势能", ["动能", "弹性势能", "机械能"]),
    ("被压缩的弹簧具有的能叫做？", "弹性势能", ["动能", "重力势能", "机械能"]),
    ("动能与势能的总和叫做？", "机械能", ["动能", "势能", "功"]),
    ("下列哪种情况物体具有重力势能？", "山顶上的石头", ["水平地面上的石头", "飞行的子弹", "压缩的弹簧"]),
    ("下列哪种情况物体具有弹性势能？", "拉开的弓", ["奔跑的人", "流动的水", "高处的物体"]),
    ("自由下落过程中，能量转化是？", "重力势能转化为动能", ["动能转化为重力势能", "动能转化为弹性势能", "弹性势能转化为动能"]),
    ("上抛的物体上升过程中，能量转化是？", "动能转化为重力势能", ["重力势能转化为动能", "动能转化为弹性势能", "弹性势能转化为重力势能"]),
    ("过山车从高处滑下的过程中，能量转化是？", "重力势能转化为动能", ["动能转化为重力势能", "动能转化为弹性势能", "机械能转化为内能"]),
    ("单摆从最低点摆向最高点时，能量转化是？", "动能转化为重力势能", ["重力势能转化为动能", "动能转化为弹性势能", "弹性势能转化为动能"]),
    ("弹跳球落地压缩的瞬间，能量转化是？", "动能转化为弹性势能", ["弹性势能转化为动能", "重力势能转化为动能", "动能转化为重力势能"]),
    ("滑雪运动员从坡顶滑下，能量转化是？", "重力势能转化为动能", ["动能转化为重力势能", "动能转化为弹性势能", "弹性势能转化为动能"]),
]

WORK_QUESTIONS: List[Tuple[str, str]] = [
    ("一个物体在水平方向受到 50 N 的力，沿力的方向移动 2 m，该力做功多少？", "W = F × s = 50 N × 2 m = 100 J"),
    ("用 100 N 的力把箱子沿地面推 3 m，做功多少？", "W = F × s = 100 N × 3 m = 300 J"),
    ("起重机用 2000 N 的力把货物竖直提升 5 m，做功多少？", "W = F × s = 2000 N × 5 m = 10000 J"),
    ("人用 30 N 的力沿水平方向推动小车前进 4 m，做功多少？", "W = F × s = 30 N × 4 m = 120 J"),
    ("运动员用 80 N 的力将铅球沿力的方向推出 10 m，做功多少？", "W = F × s = 80 N × 10 m = 800 J"),
]

POWER_QUESTIONS: List[Tuple[str, str]] = [
    ("一台机器 5 s 内做功 100 J，功率是多少？", "P = W / t = 100 J / 5 s = 20 W"),
    ("电动机 10 s 内做功 2000 J，功率是多少？", "P = W / t = 2000 J / 10 s = 200 W"),
    ("人 8 s 内做功 400 J，功率是多少？", "P = W / t = 400 J / 8 s = 50 W"),
    ("电梯 20 s 内做功 10000 J，功率是多少？", "P = W / t = 10000 J / 20 s = 500 W"),
    ("同学 4 s 内做功 120 J，功率是多少？", "P = W / t = 120 J / 4 s = 30 W"),
]

ENERGY_QUESTIONS: List[Tuple[str, str]] = [
    ("物体由于运动而具有的能是什么？", "动能"),
    ("物体由于被举高而具有的能是什么？", "重力势能"),
    ("被压缩的弹簧具有的能是什么？", "弹性势能"),
    ("动能与势能的总和是什么？", "机械能"),
    ("下列属于动能的是？", "飞行的子弹（物体由于运动而具有的能）"),
]

CONVERT_QUESTIONS: List[Tuple[str, str]] = [
    ("自由下落过程中，能量如何转化？", "重力势能转化为动能"),
    ("过山车从高处滑下时，能量如何转化？", "重力势能转化为动能"),
    ("单摆摆向最低点时，能量如何转化？", "重力势能转化为动能"),
    ("上抛的物体上升时，能量如何转化？", "动能转化为重力势能"),
    ("弹跳球落地压缩时，能量如何转化？", "动能转化为弹性势能"),
    ("滑雪运动员滑上斜坡时，能量如何转化？", "动能转化为重力势能"),
]


def make_quiz(count: int, seed: int) -> List[QuizItem]:
    """按随机种子生成 count 道四选一选择题。"""
    n = _to_int("题目数量 count", count, 1, 30)
    s = _to_int("随机种子 seed", seed, 0, 2 ** 31 - 1)
    rng = random.Random(s)
    items: List[QuizItem] = []
    for _ in range(n):
        question, answer, distractors = rng.choice(QUIZ_BANK)
        options = [answer] + list(distractors)
        rng.shuffle(options)
        index = options.index(answer)
        items.append(
            QuizItem(question=question, options=options, answer=answer, answer_index=index)
        )
    return items


def make_questions(count: int, seed: int) -> List[Question]:
    """按随机种子生成 count 道练习纸题目（四种题型混合）。"""
    n = _to_int("题目数量 count", count, 1, 30)
    s = _to_int("随机种子 seed", seed, 0, 2 ** 31 - 1)
    rng = random.Random(s)
    banks = [WORK_QUESTIONS, POWER_QUESTIONS, ENERGY_QUESTIONS, CONVERT_QUESTIONS]
    labels = ["功的计算", "功率计算", "能量形式判断", "转化场景分析"]
    questions: List[Question] = []
    for _ in range(n):
        index = rng.randrange(len(banks))
        stem, answer = rng.choice(banks[index])
        questions.append(Question(qtype=labels[index], stem=stem, answer=answer))
    return questions


# ---------- HTML 渲染 ----------

def _esc(text: str) -> str:
    """转义 HTML 文本，防止特殊字符破坏页面结构。"""
    return html.escape(text, quote=True)


def _page_head(title: str, extra_css: str) -> str:
    """拼装 HTML 页面头部（含样式）。"""
    css = (
        "body { font-family: 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif; "
        "color: #1e293b; margin: 24px auto; max-width: 860px; padding: 0 16px; background: #ffffff; }\n"
        "h1 { text-align: center; color: #1e3a8a; }\n"
        ".card { border: 1px solid #cbd5e1; border-radius: 10px; padding: 12px 16px; margin: 12px 0; "
        "background: #f8fafc; }\n"
        ".card h2 { margin: 0 0 6px; color: #0f172a; }\n"
        ".formula { font-size: 24px; font-weight: bold; color: #1d4ed8; margin: 6px 0; }\n"
        ".unit { color: #64748b; font-size: 13px; }\n"
    )
    if extra_css:
        css += extra_css + "\n"
    return "\n".join(
        [
            "<!DOCTYPE html>",
            '<html lang="zh-CN">',
            "<head>",
            '<meta charset="utf-8">',
            "<title>%s</title>" % _esc(title),
            "<style>",
            css,
            "</style>",
            "</head>",
            "<body>",
        ]
    )


_SHEET_CSS = (
    "@page { size: A4; margin: 1.5cm; }\n"
    "body { max-width: 210mm; margin: 0 auto; padding: 24px; }\n"
    ".meta { font-size: 14px; margin: 8px 0 16px; }\n"
    ".questions li { margin: 14px 0; }\n"
    ".qtype { color: #b45309; font-size: 12px; border: 1px solid #fcd34d; "
    "border-radius: 4px; padding: 1px 6px; margin-right: 8px; }\n"
    ".blank { margin-top: 8px; color: #475569; }\n"
    ".answers { page-break-before: always; }\n"
)

_DEMO_CSS = (
    ".demo-box { border: 1px solid #cbd5e1; border-radius: 10px; padding: 16px; "
    "margin: 16px 0; background: #f8fafc; }\n"
    "svg { display: block; margin: 0 auto; max-width: 100%; }\n"
)


def render_cards() -> str:
    """生成公式卡与能量卡混合的 HTML 页面。"""
    parts = [_page_head("功、功率与机械能 知识卡片", "")]
    parts.append("<h1>功、功率与机械能 知识卡片</h1>")
    for title, formula, unit, note in FORMULA_CARDS:
        parts.append('<div class="card">')
        parts.append("<h2>%s</h2>" % _esc(title))
        parts.append('<div class="formula">%s</div>' % _esc(formula))
        parts.append('<div class="unit">单位：%s　说明：%s</div>' % (_esc(unit), _esc(note)))
        parts.append("</div>")
    for energy in ENERGY_TYPES:
        parts.append('<div class="card">')
        parts.append("<h2>%s</h2>" % _esc(energy.name))
        parts.append("<p><b>定义：</b>%s</p>" % _esc(energy.definition))
        parts.append("<p><b>影响因素：</b>%s</p>" % _esc(energy.factor))
        parts.append("<p><b>例子：</b>%s</p>" % _esc(energy.example))
        parts.append("</div>")
    parts.append("</body></html>")
    return "\n".join(parts)


def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """生成 A4 练习纸 HTML，可选附带参考答案页。"""
    parts = [_page_head("功、功率与机械能 练习纸", _SHEET_CSS)]
    parts.append("<h1>功、功率与机械能 练习纸</h1>")
    parts.append('<p class="meta">姓名：________　班级：________　日期：________</p>')
    parts.append('<ol class="questions">')
    for i, q in enumerate(questions, 1):
        parts.append("<li>")
        parts.append('<span class="qtype">%s</span>' % _esc(q.qtype))
        parts.append("<div>%d. %s</div>" % (i, _esc(q.stem)))
        parts.append('<div class="blank">答：________________________</div>')
        parts.append("</li>")
    parts.append("</ol>")
    if answers:
        parts.append('<div class="answers">')
        parts.append("<h2>参考答案</h2>")
        parts.append("<ol>")
        for q in questions:
            parts.append("<li><span>%s</span> %s</li>" % (_esc(q.qtype), _esc(q.answer)))
        parts.append("</ol>")
        parts.append("</div>")
    parts.append("</body></html>")
    return "\n".join(parts)


def render_demo() -> str:
    """生成演示页：功与功率公式卡片 + 过山车动能势能转化 SVG。"""
    parts = [_page_head("功、功率与机械能 演示", _DEMO_CSS)]
    parts.append("<h1>功、功率与机械能 演示</h1>")
    parts.append('<div class="demo-box">')
    parts.append("<h2>功与功率公式</h2>")
    for title, formula, unit, note in FORMULA_CARDS[:2]:
        parts.append('<div class="card">')
        parts.append("<h3>%s</h3>" % _esc(title))
        parts.append('<div class="formula">%s</div>' % _esc(formula))
        parts.append('<div class="unit">单位：%s　说明：%s</div>' % (_esc(unit), _esc(note)))
        parts.append("</div>")
    parts.append("</div>")
    parts.append('<div class="demo-box">')
    parts.append("<h2>动能与势能相互转化：过山车</h2>")
    parts.append('<svg viewBox="0 0 640 320" xmlns="http://www.w3.org/2000/svg">')
    parts.append(
        '<path d="M 60 80 C 160 80, 200 250, 330 250 C 460 250, 500 90, 580 110" '
        'fill="none" stroke="#334155" stroke-width="6"/>'
    )
    parts.append('<circle cx="60" cy="80" r="10" fill="#e11d48"/>')
    parts.append('<circle cx="330" cy="250" r="10" fill="#0284c7"/>')
    parts.append(
        '<text x="60" y="55" font-size="16" text-anchor="middle">%s</text>'
        % _esc("高点：重力势能大、动能小")
    )
    parts.append(
        '<text x="330" y="290" font-size="16" text-anchor="middle">%s</text>'
        % _esc("低点：动能大、重力势能小")
    )
    parts.append(
        '<text x="320" y="20" font-size="14" text-anchor="middle">%s</text>'
        % _esc("过山车：动能与势能相互转化，忽略摩擦时机械能守恒")
    )
    parts.append("</svg>")
    parts.append("</div>")
    parts.append("</body></html>")
    return "\n".join(parts)
