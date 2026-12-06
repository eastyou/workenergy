# -*- coding: utf-8 -*-
"""workenergy：初中物理，功、功率与机械能。

提供功与功率计算、能量形式知识、动能势能转化场景、
四选一练习题生成，以及知识卡片 / A4 练习纸 / 演示页的 HTML 渲染。
"""

from .core import (
    CONVERT_SCENARIOS,
    ENERGY_TYPES,
    EnergyType,
    Question,
    QuizItem,
    convert_info,
    energy_info,
    make_questions,
    make_quiz,
    normalize_kind,
    power,
    render_cards,
    render_demo,
    render_sheet,
    work_done,
)

__version__ = "0.1.0"

__all__ = [
    "CONVERT_SCENARIOS",
    "ENERGY_TYPES",
    "EnergyType",
    "Question",
    "QuizItem",
    "convert_info",
    "energy_info",
    "make_questions",
    "make_quiz",
    "normalize_kind",
    "power",
    "render_cards",
    "render_demo",
    "render_sheet",
    "work_done",
    "__version__",
]
