# -*- coding: utf-8 -*-
"""workenergy 单元测试：计算、知识数据、题库、HTML 渲染与命令行。"""

import html.parser
import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from typing import List, Tuple

from workenergy import (
    CONVERT_SCENARIOS,
    ENERGY_TYPES,
    EnergyType,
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
from workenergy.cli import main


def run_main(argv: List[str]) -> Tuple[int, str, str]:
    """运行 main 并捕获 stdout 与 stderr。"""
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def check_parseable(text: str) -> None:
    """用 html.parser 解析文本，若不可解析则抛出异常。"""
    parser = html.parser.HTMLParser()
    parser.feed(text)
    parser.close()


def quiz_signature(count: int, seed: int) -> List[Tuple[str, Tuple[str, ...], int]]:
    """生成 quiz 的稳定签名（题目、选项元组、答案下标）。"""
    items = make_quiz(count, seed)
    return [
        (item.question, tuple(item.options), item.answer_index) for item in items
    ]


class TestWorkDone(unittest.TestCase):
    """功 W = F × s 的计算与边界。"""

    def test_work_done_normal(self) -> None:
        self.assertEqual(work_done(50, 2), 100.0)

    def test_work_done_float_result(self) -> None:
        self.assertAlmostEqual(work_done(0.5, 0.2), 0.1, places=9)

    def test_work_done_string_inputs(self) -> None:
        self.assertEqual(work_done("50", "2"), 100.0)

    def test_work_done_zero_force(self) -> None:
        with self.assertRaises(ValueError):
            work_done(0, 2)

    def test_work_done_zero_distance(self) -> None:
        with self.assertRaises(ValueError):
            work_done(50, 0)

    def test_work_done_negative_force(self) -> None:
        with self.assertRaises(ValueError):
            work_done(-5, 2)

    def test_work_done_negative_distance(self) -> None:
        with self.assertRaises(ValueError):
            work_done(50, -2)

    def test_work_done_force_over_max(self) -> None:
        with self.assertRaises(ValueError):
            work_done(1e6 + 1, 2)

    def test_work_done_distance_over_max(self) -> None:
        with self.assertRaises(ValueError):
            work_done(50, 1e4 + 1)

    def test_work_done_force_max_ok(self) -> None:
        self.assertEqual(work_done(1e6, 0.5), 5e5)

    def test_work_done_distance_max_ok(self) -> None:
        self.assertEqual(work_done(1e5, 1e4), 1e9)

    def test_work_done_result_over_limit(self) -> None:
        with self.assertRaises(ValueError):
            work_done(1e6, 1e4)

    def test_work_done_nan(self) -> None:
        with self.assertRaises(ValueError):
            work_done(float("nan"), 2)

    def test_work_done_infinity(self) -> None:
        with self.assertRaises(ValueError):
            work_done(float("inf"), 2)

    def test_work_done_bool(self) -> None:
        with self.assertRaises(ValueError):
            work_done(True, 2)

    def test_work_done_nonnumeric(self) -> None:
        with self.assertRaises(ValueError):
            work_done("abc", 2)


class TestPower(unittest.TestCase):
    """功率 P = W / t 的计算与边界。"""

    def test_power_normal(self) -> None:
        self.assertEqual(power(100, 5), 20.0)

    def test_power_string_inputs(self) -> None:
        self.assertEqual(power("100", "5"), 20.0)

    def test_power_zero_work(self) -> None:
        with self.assertRaises(ValueError):
            power(0, 5)

    def test_power_zero_time(self) -> None:
        with self.assertRaises(ValueError):
            power(100, 0)

    def test_power_negative_time(self) -> None:
        with self.assertRaises(ValueError):
            power(100, -5)

    def test_power_work_over_max(self) -> None:
        with self.assertRaises(ValueError):
            power(1e9 + 1, 5)

    def test_power_time_over_max(self) -> None:
        with self.assertRaises(ValueError):
            power(100, 1e6 + 1)

    def test_power_max_bounds_ok(self) -> None:
        self.assertEqual(power(1e9, 1e6), 1000.0)

    def test_power_nan(self) -> None:
        with self.assertRaises(ValueError):
            power(float("nan"), 5)


class TestEnergyTypes(unittest.TestCase):
    """能量形式数据与查询。"""

    def test_energy_types_count(self) -> None:
        self.assertEqual(len(ENERGY_TYPES), 4)

    def test_energy_types_names(self) -> None:
        names = [item.name for item in ENERGY_TYPES]
        self.assertEqual(
            set(names), {"动能", "重力势能", "弹性势能", "机械能"}
        )

    def test_energy_types_names_unique(self) -> None:
        names = [item.name for item in ENERGY_TYPES]
        self.assertEqual(len(names), len(set(names)))

    def test_energy_types_fields_nonempty(self) -> None:
        for item in ENERGY_TYPES:
            self.assertTrue(item.name.strip())
            self.assertTrue(item.definition.strip())
            self.assertTrue(item.factor.strip())
            self.assertTrue(item.example.strip())

    def test_energy_info_kinetic(self) -> None:
        item = energy_info("动能")
        self.assertIsInstance(item, EnergyType)
        self.assertIn("运动", item.definition)
        self.assertIn("速度", item.factor)

    def test_energy_info_gravity(self) -> None:
        item = energy_info("重力势能")
        self.assertIn("被举高", item.definition)

    def test_energy_info_elastic(self) -> None:
        item = energy_info("弹性势能")
        self.assertIn("形变", item.definition)

    def test_energy_info_mechanical(self) -> None:
        item = energy_info("机械能")
        self.assertIn("总和", item.definition)

    def test_normalize_kind_strip(self) -> None:
        self.assertEqual(normalize_kind(" 动能 "), "动能")

    def test_normalize_kind_unknown(self) -> None:
        with self.assertRaises(ValueError) as cm:
            normalize_kind("热能")
        self.assertIn("可选", str(cm.exception))

    def test_normalize_kind_empty(self) -> None:
        with self.assertRaises(ValueError):
            normalize_kind("   ")

    def test_normalize_kind_none(self) -> None:
        with self.assertRaises(ValueError):
            normalize_kind(None)  # type: ignore[arg-type]

    def test_energy_info_unknown(self) -> None:
        with self.assertRaises(ValueError) as cm:
            energy_info("不存在的形式")
        self.assertIn("可选", str(cm.exception))


class TestConvert(unittest.TestCase):
    """动能势能转化场景。"""

    def test_convert_scenarios_count(self) -> None:
        self.assertGreaterEqual(len(CONVERT_SCENARIOS), 6)

    def test_convert_scenarios_required_names(self) -> None:
        names = [s for s, _ in CONVERT_SCENARIOS]
        for required in ("自由下落", "过山车", "单摆", "弹跳球", "上抛", "滑雪"):
            self.assertIn(required, names)

    def test_convert_scenarios_names_unique(self) -> None:
        names = [s for s, _ in CONVERT_SCENARIOS]
        self.assertEqual(len(names), len(set(names)))

    def test_convert_scenarios_fields_nonempty(self) -> None:
        for name, explanation in CONVERT_SCENARIOS:
            self.assertTrue(name.strip())
            self.assertTrue(explanation.strip())

    def test_convert_info_known(self) -> None:
        text = convert_info("自由下落")
        self.assertIn("重力势能转化为动能", text)

    def test_convert_info_all_scenarios(self) -> None:
        for name, _ in CONVERT_SCENARIOS:
            self.assertTrue(convert_info(name).strip())

    def test_convert_info_unknown(self) -> None:
        with self.assertRaises(ValueError) as cm:
            convert_info("蹦极")
        self.assertIn("可选", str(cm.exception))

    def test_convert_info_empty(self) -> None:
        with self.assertRaises(ValueError):
            convert_info("")


class TestQuiz(unittest.TestCase):
    """四选一练习题生成。"""

    def test_quiz_default_count(self) -> None:
        self.assertEqual(len(make_quiz(10, 1)), 10)

    def test_quiz_count_one(self) -> None:
        self.assertEqual(len(make_quiz(1, 1)), 1)

    def test_quiz_count_max(self) -> None:
        self.assertEqual(len(make_quiz(30, 1)), 30)

    def test_quiz_same_seed_reproducible(self) -> None:
        self.assertEqual(quiz_signature(10, 1), quiz_signature(10, 1))

    def test_quiz_different_seed_differs(self) -> None:
        self.assertNotEqual(quiz_signature(30, 1), quiz_signature(30, 2))

    def test_quiz_options_length_four(self) -> None:
        for item in make_quiz(10, 1):
            self.assertEqual(len(item.options), 4)

    def test_quiz_options_distinct(self) -> None:
        for item in make_quiz(10, 1):
            self.assertEqual(len(set(item.options)), 4)

    def test_quiz_contains_correct_answer(self) -> None:
        for item in make_quiz(10, 1):
            self.assertIn(item.answer, item.options)

    def test_quiz_answer_index_matches(self) -> None:
        for item in make_quiz(10, 1):
            self.assertEqual(item.options[item.answer_index], item.answer)

    def test_quiz_answer_index_in_range(self) -> None:
        for item in make_quiz(10, 1):
            self.assertGreaterEqual(item.answer_index, 0)
            self.assertLess(item.answer_index, 4)

    def test_quiz_question_nonempty(self) -> None:
        for item in make_quiz(10, 1):
            self.assertTrue(item.question.strip())

    def test_quiz_count_zero(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(0, 1)

    def test_quiz_count_negative(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(-3, 1)

    def test_quiz_count_over_max(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(31, 1)

    def test_quiz_count_nonnumeric(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz("abc", 1)

    def test_quiz_count_bool(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(True, 1)

    def test_quiz_seed_min(self) -> None:
        self.assertEqual(len(make_quiz(5, 0)), 5)

    def test_quiz_seed_max(self) -> None:
        self.assertEqual(len(make_quiz(5, 2 ** 31 - 1)), 5)

    def test_quiz_seed_over_max(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, 2 ** 31)

    def test_quiz_seed_negative(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, -1)

    def test_quiz_seed_bool(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, True)


class TestQuestions(unittest.TestCase):
    """练习纸题目生成。"""

    def test_questions_count(self) -> None:
        self.assertEqual(len(make_questions(8, 1)), 8)

    def test_questions_same_seed(self) -> None:
        q1 = [(q.qtype, q.stem, q.answer) for q in make_questions(8, 1)]
        q2 = [(q.qtype, q.stem, q.answer) for q in make_questions(8, 1)]
        self.assertEqual(q1, q2)

    def test_questions_types_valid(self) -> None:
        valid = {"功的计算", "功率计算", "能量形式判断", "转化场景分析"}
        for q in make_questions(12, 3):
            self.assertIn(q.qtype, valid)

    def test_questions_stem_nonempty(self) -> None:
        for q in make_questions(12, 3):
            self.assertTrue(q.stem.strip())

    def test_questions_answer_nonempty(self) -> None:
        for q in make_questions(12, 3):
            self.assertTrue(q.answer.strip())

    def test_questions_count_min(self) -> None:
        self.assertEqual(len(make_questions(1, 1)), 1)

    def test_questions_count_max(self) -> None:
        self.assertEqual(len(make_questions(30, 1)), 30)

    def test_questions_count_zero(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(0, 1)

    def test_questions_count_over_max(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(31, 1)

    def test_questions_seed_over_max(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(4, 2 ** 31)

    def test_questions_seed_negative(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(4, -1)

    def test_questions_count_bool(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(True, 1)


class TestRender(unittest.TestCase):
    """HTML 渲染。"""

    def test_render_cards_contains_title(self) -> None:
        self.assertIn("知识卡片", render_cards())

    def test_render_cards_contains_energy_names(self) -> None:
        html_text = render_cards()
        for item in ENERGY_TYPES:
            self.assertIn(item.name, html_text)

    def test_render_cards_contains_formula(self) -> None:
        self.assertIn("W = F × s", render_cards())

    def test_render_cards_parseable(self) -> None:
        check_parseable(render_cards())

    def test_render_sheet_parseable(self) -> None:
        check_parseable(render_sheet(make_questions(8, 1), True))

    def test_render_sheet_contains_stem(self) -> None:
        questions = make_questions(8, 1)
        html_text = render_sheet(questions, False)
        self.assertIn(questions[0].stem, html_text)

    def test_render_sheet_answers_included(self) -> None:
        questions = make_questions(8, 1)
        html_text = render_sheet(questions, True)
        self.assertIn("参考答案", html_text)
        self.assertIn(questions[0].answer, html_text)

    def test_render_sheet_no_answers(self) -> None:
        html_text = render_sheet(make_questions(8, 1), False)
        self.assertNotIn("参考答案", html_text)

    def test_render_sheet_empty_questions(self) -> None:
        html_text = render_sheet([], False)
        self.assertIn("练习纸", html_text)
        check_parseable(html_text)

    def test_render_demo_contains_svg(self) -> None:
        self.assertIn("<svg", render_demo())

    def test_render_demo_contains_high_low(self) -> None:
        html_text = render_demo()
        self.assertIn("高点", html_text)
        self.assertIn("低点", html_text)

    def test_render_demo_parseable(self) -> None:
        check_parseable(render_demo())


class TestCli(unittest.TestCase):
    """命令行冒烟与错误处理。"""

    def test_main_work_success(self) -> None:
        code, out, err = run_main(["work", "--force", "50", "--distance", "2"])
        self.assertEqual(code, 0)
        self.assertIn("W = F × s", out)
        self.assertIn("100.00 J", out)

    def test_main_power_success(self) -> None:
        code, out, err = run_main(["power", "--work", "100", "--time", "5"])
        self.assertEqual(code, 0)
        self.assertIn("P = W / t", out)
        self.assertIn("20.00 W", out)

    def test_main_energy_success(self) -> None:
        code, out, err = run_main(["energy", "--kind", "动能"])
        self.assertEqual(code, 0)
        self.assertIn("能量形式：动能", out)
        self.assertIn("定义", out)

    def test_main_energy_strip(self) -> None:
        code, out, err = run_main(["energy", "--kind", " 机械能 "])
        self.assertEqual(code, 0)

    def test_main_convert_success(self) -> None:
        code, out, err = run_main(["convert", "--scenario", "自由下落"])
        self.assertEqual(code, 0)
        self.assertIn("转化场景：自由下落", out)
        self.assertIn("重力势能转化为动能", out)

    def test_main_quiz_success(self) -> None:
        code, out, err = run_main(["quiz", "--count", "3", "--seed", "1"])
        self.assertEqual(code, 0)
        self.assertIn("1.", out)
        self.assertIn("答案：", out)

    def test_main_quiz_seed_reproducible(self) -> None:
        code1, out1, err1 = run_main(["quiz", "--count", "5", "--seed", "7"])
        code2, out2, err2 = run_main(["quiz", "--count", "5", "--seed", "7"])
        self.assertEqual(code1, 0)
        self.assertEqual(code2, 0)
        self.assertEqual(out1, out2)

    def test_main_cards_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cards.html")
            code, out, err = run_main(["cards", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))
            with open(path, "r", encoding="utf-8") as f:
                check_parseable(f.read())

    def test_main_sheet_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, out, err = run_main(["sheet", "--count", "6", "--seed", "2", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))

    def test_main_sheet_answers_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, out, err = run_main(
                ["sheet", "--count", "6", "--seed", "2", "--answers", "-o", path]
            )
            self.assertEqual(code, 0)
            with open(path, "r", encoding="utf-8") as f:
                self.assertIn("参考答案", f.read())

    def test_main_sheet_no_answers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, out, err = run_main(["sheet", "--count", "6", "-o", path])
            self.assertEqual(code, 0)
            with open(path, "r", encoding="utf-8") as f:
                self.assertNotIn("参考答案", f.read())

    def test_main_demo_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "demo.html")
            code, out, err = run_main(["demo", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))

    def test_main_unknown_kind_returns_2(self) -> None:
        code, out, err = run_main(["energy", "--kind", "热能"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)
        self.assertIn("可选", err)

    def test_main_unknown_scenario_returns_2(self) -> None:
        code, out, err = run_main(["convert", "--scenario", "蹦极"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)
        self.assertIn("可选", err)

    def test_main_invalid_force_returns_2(self) -> None:
        code, out, err = run_main(["work", "--force", "0", "--distance", "2"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_invalid_distance_returns_2(self) -> None:
        code, out, err = run_main(["work", "--force", "50", "--distance", "-1"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_invalid_work_returns_2(self) -> None:
        code, out, err = run_main(["power", "--work", "0", "--time", "5"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_invalid_time_returns_2(self) -> None:
        code, out, err = run_main(["power", "--work", "100", "--time", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_invalid_count_returns_2(self) -> None:
        code, out, err = run_main(["quiz", "--count", "31", "--seed", "1"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_invalid_seed_returns_2(self) -> None:
        code, out, err = run_main(["sheet", "--count", "4", "--seed", "-1", "-o", "x.html"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_write_failure_returns_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "no_dir", "cards.html")
            code, out, err = run_main(["cards", "-o", path])
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)

    def test_main_unknown_command_exits_2(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            main(["bogus"])
        self.assertEqual(cm.exception.code, 2)

    def test_main_missing_argument_exits_2(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            main(["work"])
        self.assertEqual(cm.exception.code, 2)

    def test_main_help_exits_0(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            main(["--help"])
        self.assertEqual(cm.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
