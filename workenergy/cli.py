# -*- coding: utf-8 -*-
"""命令行入口：初中物理，功、功率与机械能。

子命令：work / power / energy / convert / quiz / cards / sheet / demo。
"""

import argparse
import sys
from typing import Optional, Sequence

from .core import (
    convert_info,
    energy_info,
    make_questions,
    make_quiz,
    power,
    render_cards,
    render_demo,
    render_sheet,
    work_done,
)


def _ensure_utf8_console() -> None:
    """尝试把 stdout / stderr 调整为 UTF-8 编码，失败则忽略。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8")
        except ValueError:
            pass
        except OSError:
            pass


def _fmt(value: float) -> str:
    """保留两位小数。"""
    return "%.2f" % value


def _write_file(path: str, content: str) -> None:
    """以 UTF-8 编码写文件，失败转成中文 ValueError。"""
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except OSError as exc:
        raise ValueError("无法写入文件 %s：%s" % (path, exc))


def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="workenergy",
        description="初中物理：功、功率与机械能（W = F × s，P = W / t）",
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="子命令")

    work_p = sub.add_parser("work", help="计算功 W = F × s")
    work_p.add_argument("--force", required=True, help="力 F（N），0 < F ≤ 1000000")
    work_p.add_argument("--distance", required=True, help="距离 s（m），0 < s ≤ 10000")

    power_p = sub.add_parser("power", help="计算功率 P = W / t")
    power_p.add_argument("--work", required=True, help="功 W（J），0 < W ≤ 1000000000")
    power_p.add_argument("--time", required=True, help="时间 t（s），0 < t ≤ 1000000")

    energy_p = sub.add_parser("energy", help="查看能量形式")
    energy_p.add_argument(
        "--kind", required=True, help="能量形式：动能/重力势能/弹性势能/机械能"
    )

    convert_p = sub.add_parser("convert", help="查看动能势能转化场景")
    convert_p.add_argument("--scenario", required=True, help="转化场景名称")

    quiz_p = sub.add_parser("quiz", help="生成四选一练习题")
    quiz_p.add_argument("--count", default="10", help="题目数量（1~30），默认 10")
    quiz_p.add_argument("--seed", default="1", help="随机种子（0~2147483647），默认 1")

    cards_p = sub.add_parser("cards", help="生成知识卡片 HTML")
    cards_p.add_argument("-o", "--output", default="cards.html", help="输出文件，默认 cards.html")

    sheet_p = sub.add_parser("sheet", help="生成 A4 练习纸 HTML")
    sheet_p.add_argument("--count", default="8", help="题目数量（1~30），默认 8")
    sheet_p.add_argument("--seed", default="1", help="随机种子（0~2147483647），默认 1")
    sheet_p.add_argument("-o", "--output", default="sheet.html", help="输出文件，默认 sheet.html")
    sheet_p.add_argument("--answers", action="store_true", help="附带参考答案页")

    demo_p = sub.add_parser("demo", help="生成演示页 HTML")
    demo_p.add_argument("-o", "--output", default="demo.html", help="输出文件，默认 demo.html")

    return parser


def _run(args: argparse.Namespace) -> int:
    """执行子命令，返回退出码。"""
    command = args.command
    if command == "work":
        w = work_done(args.force, args.distance)
        print("功的计算公式：W = F × s")
        print("代入：W = %s N × %s m" % (_fmt(float(args.force)), _fmt(float(args.distance))))
        print("结果：W = %s J" % _fmt(w))
        return 0
    if command == "power":
        p = power(args.work, args.time)
        print("功率的计算公式：P = W / t")
        print("代入：P = %s J / %s s" % (_fmt(float(args.work)), _fmt(float(args.time))))
        print("结果：P = %s W" % _fmt(p))
        return 0
    if command == "energy":
        item = energy_info(args.kind)
        print("能量形式：%s" % item.name)
        print("定义：%s" % item.definition)
        print("影响因素：%s" % item.factor)
        print("例子：%s" % item.example)
        return 0
    if command == "convert":
        explanation = convert_info(args.scenario)
        print("转化场景：%s" % args.scenario.strip())
        print("说明：%s" % explanation)
        return 0
    if command == "quiz":
        items = make_quiz(args.count, args.seed)
        for i, item in enumerate(items, 1):
            print("%d. %s" % (i, item.question))
            for j, option in enumerate(item.options):
                print("   %s. %s" % (chr(ord("A") + j), option))
            print("   答案：%s" % chr(ord("A") + item.answer_index))
        return 0
    if command == "cards":
        _write_file(args.output, render_cards())
        print("已生成：%s" % args.output)
        return 0
    if command == "sheet":
        questions = make_questions(args.count, args.seed)
        _write_file(args.output, render_sheet(questions, args.answers))
        print("已生成：%s" % args.output)
        return 0
    if command == "demo":
        _write_file(args.output, render_demo())
        print("已生成：%s" % args.output)
        return 0
    raise ValueError("未知子命令：%s" % command)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """命令行入口：成功返回 0，输入非法或写文件失败返回 2。"""
    _ensure_utf8_console()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
