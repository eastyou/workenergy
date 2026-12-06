# workenergy

[![CI](https://github.com/eastyou/workenergy/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/workenergy/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

workenergy 是面向初中物理的「功、功率与机械能」命令行工具与库。它内置功 W = F × s、功率 P = W / t 的计算，动能、重力势能、弹性势能与机械能四种能量形式的知识条目，以及自由下落、过山车、单摆、弹跳球、上抛、滑雪等动能与势能相互转化场景，可生成四选一练习题、知识卡片、A4 练习纸与演示页。

## 特性

- 计算功 W = F × s 与功率 P = W / t，结果保留 2 位小数并带单位（J / W）。
- 内置四种能量形式（动能、重力势能、弹性势能、机械能）的定义、影响因素与例子。
- 内置六个动能势能转化场景（自由下落、过山车、单摆、弹跳球、上抛、滑雪）。
- 生成四选一练习题（公式、单位、能量形式、转化），选项互不相同且含正确答案，同一随机种子结果一致。
- 生成公式卡与能量卡混合的知识卡片 HTML、A4 练习纸 HTML（可选答案页）与含过山车 SVG 的演示页。
- 全部输入做合法性校验（正数、有限、范围），非法输入输出中文错误信息并返回退出码 2。
- 零第三方依赖，仅用 Python 标准库，兼容 Python 3.9 及以上版本。

## 安装

```bash
pip install .
```

也可以不安装，直接在仓库目录运行：

```bash
python3 -m workenergy --help
```

## 使用

```bash
$ python3 -m workenergy work --force 50 --distance 2
功的计算公式：W = F × s
代入：W = 50.00 N × 2.00 m
结果：W = 100.00 J

$ python3 -m workenergy power --work 100 --time 5
功率的计算公式：P = W / t
代入：P = 100.00 J / 5.00 s
结果：P = 20.00 W

$ python3 -m workenergy energy --kind 动能
能量形式：动能
定义：物体由于运动而具有的能叫做动能。
影响因素：物体的质量越大、速度越大，动能就越大。
例子：飞行的子弹、奔跑的人、流动的水都具有动能。

$ python3 -m workenergy convert --scenario 自由下落
转化场景：自由下落
说明：物体从高处自由下落时，高度减小、速度增大：重力势能转化为动能；忽略空气阻力时机械能守恒。

$ python3 -m workenergy quiz --count 3 --seed 1
1. 功的单位是？
   A. 牛顿（N）
   B. 帕斯卡（Pa）
   C. 瓦特（W）
   D. 焦耳（J）
   答案：D
2. 上抛的物体上升过程中，能量转化是？
   A. 动能转化为重力势能
   B. 动能转化为弹性势能
   C. 重力势能转化为动能
   D. 弹性势能转化为重力势能
   答案：A
3. 力的单位是？
   A. 瓦特（W）
   B. 米每秒（m/s）
   C. 焦耳（J）
   D. 牛顿（N）
   答案：D

$ python3 -m workenergy cards -o cards.html
已生成：cards.html

$ python3 -m workenergy sheet --count 8 --seed 1 -o sheet.html --answers
已生成：sheet.html

$ python3 -m workenergy demo -o demo.html
已生成：demo.html
```

### 参数

| 子命令 | 参数 | 说明 | 范围 |
| --- | --- | --- | --- |
| work | --force | 力 F（N） | 0 < F ≤ 1000000 |
| work | --distance | 距离 s（m） | 0 < s ≤ 10000 |
| power | --work | 功 W（J） | 0 < W ≤ 1000000000 |
| power | --time | 时间 t（s） | 0 < t ≤ 1000000 |
| energy | --kind | 能量形式 | 动能/重力势能/弹性势能/机械能 |
| convert | --scenario | 转化场景 | 自由下落/过山车/单摆/弹跳球/上抛/滑雪 |
| quiz | --count | 题目数量 | 1~30，默认 10 |
| quiz | --seed | 随机种子 | 0~2147483647，默认 1 |
| cards | -o, --output | 输出文件 | 默认 cards.html |
| sheet | --count | 题目数量 | 1~30，默认 8 |
| sheet | --seed | 随机种子 | 0~2147483647，默认 1 |
| sheet | --answers | 附带参考答案页 | 开关 |
| sheet | -o, --output | 输出文件 | 默认 sheet.html |
| demo | -o, --output | 输出文件 | 默认 demo.html |

未知的 --kind 或 --scenario 会抛出中文 ValueError 并列出可选值。

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 成功 |
| 2 | 输入非法或写文件失败（同时向 stderr 输出「错误：…」） |

## 作为库使用

```python
import workenergy
from workenergy import EnergyType, QuizItem

# 计算功与功率
w = workenergy.work_done(50, 2)        # 100.0（J）
p = workenergy.power(100, 5)           # 20.0（W）

# 查询能量形式
info: EnergyType = workenergy.energy_info("动能")
print(info.definition)                 # 物体由于运动而具有的能叫做动能。

# 查询转化场景
print(workenergy.convert_info("过山车"))

# 生成练习题（同一 seed 结果一致）
items: List[QuizItem] = workenergy.make_quiz(count=10, seed=1)
questions = workenergy.make_questions(count=8, seed=1)

# 渲染 HTML
cards_html = workenergy.render_cards()
sheet_html = workenergy.render_sheet(questions, answers=True)
demo_html = workenergy.render_demo()
```

## 开发与测试

仓库使用 Python 标准库与内置 unittest，零第三方依赖：

```bash
python3 -m unittest discover -s tests -v
```

共 115 个测试用例，覆盖正常值、边界（0、负数、超范围、空输入、未知名称）、
main 返回 2 且 stderr 含「错误：」、HTML/SVG 可被 html.parser 解析、
随机种子可复现以及全部 8 个子命令。已在 Python 3.9.6 与 3.15.2 两个解释器上通过。

## License

[MIT](LICENSE) © 2026 eastyou
