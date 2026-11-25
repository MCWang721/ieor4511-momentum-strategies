# IEOR 4511 · Momentum Strategies

本组研究动量组合的择时与对冲。首版合并了完整版 `momentum_priority1_fixed_20261116` 的 Python 模块，以及 `evaluation_and_fix_2024-26` 的两个 Skew-t 修正评估脚本。下文记录这两份交付的对应关系，供后续分支迭代时核对。

## Clone 后会拿到什么

`main` 共 **21 个文件**，包括 9 份 Notebook、9 个 Python 文件、1 份依赖清单、README 和 Git 的忽略规则。

| 文件位置 | 已上传的文件 | 用途 |
|---|---|---|
| 项目根目录 | `README.md`、`.gitignore`、`requirements.txt`、`run_all.py` | 项目说明、提交范围、Python 依赖，以及运行 A–I 的入口 |
| `code/` | `portfolio_accounting.py`、`strategy_core.py`、`skewt_core.py` | 组合持仓与收益核算、策略计算、Skew-t 模型 |
| `code/` | `test_portfolio_accounting.py`、`test_strategies.py`、`verify_full_ledger.py` | 核算测试、策略验证、完整持仓账本对账 |
| [code/](code/) | A–I 九份 Notebook，文件名以 1–9 开头 | 源码和方法说明。组员可直接打开 [Notebook E](code/5_crash_hedge_significance.ipynb)，在任务分支修改并提交 PR。 |
| `evaluation_and_fix_2024-26/` | `D_skewt_fixes.py`、`D_skewt_fixes_oos.py` | 设计与验证修正方案、评估已选方案的样本外表现 |

## 哪些文件保存在本地

以下路径相对于项目根目录。GitHub 上的代码和同名本地目录可以有不同内容，例如本地补充分析目录有 7 个文件，其中只有 2 个 Python 脚本随仓库分发。

| 本地位置 | 保存的内容 |
|---|---|
| `data/`、`author_package/`、`baseline/` | CRSP 原始日度 Parquet、因子文件、作者复现所用的 Excel/MAT，以及历史对照结果 |
| 原始完整版 ZIP 中的 `code/*.ipynb` | 带输出的原始 Notebook。仓库副本清除了运行输出和附件，Notebook I 对单只股票的价格及收益使用本地账本计算，正文和打印提示中省去了原稿摘录的数值。 |
| `code/output/` | 完整版的持仓账本、B2/C 日度表、参数缓存和各阶段结果 |
| `evaluation_and_fix_2024-26/` | 补充包的两张输入表 `B2_strategies_daily.csv`、`C_skewt_daily.csv`，以及三个输出 `D_oos_performance.csv`、`D_oos_table.tex`、`D_variant_positions.csv` |
| `result/`、`paper/` | HTML/PDF 研究报告与论文原稿 `evaluation (24-26).tex`。原交付 ZIP 也仅在本地留存。 |

安装依赖后，可从仓库根目录运行 `python code/test_portfolio_accounting.py`，用脚本自带的小例子检查组合核算。完整回测需通过学校授权渠道配置上表所列的本地输入，并创建 `result/` 目录供运行器写入 HTML。运行单个下游 Notebook 前请准备好它所读取的上游输出。[WRDS 数据下载与分析政策](https://wrds-www.wharton.upenn.edu/pages/about/data-download-and-analysis-policy/)

## 论文表格对应哪一套输入

Notebook B 和 C 会分别写出 `B2_strategies_daily.csv` 和 `C_skewt_daily.csv`，修正评估脚本再读取这两个文件。**两份交付各自包含一对同名 CSV，列和日期相同，但部分数值不同。** B2 的 WML 日收益在近期窗口的 563 个交易日都有差异，C 的部分状态差异在 2024 年之前就已出现。差异来自哪个上游版本或参数缓存，仍待核对。

用同一份评估代码、同一个已选定变体（`risk z-score | signed`），在 2024 年 1 月至 2026 年 3 月的同一窗口复算，结果如下。

| 使用的一对输入 | 本地整合版中的位置 | 修正策略 Sharpe | DM2016 Sharpe |
|---|---|---:|---:|
| 补充包随附的 B2 和 C | `evaluation_and_fix_2024-26/` | 0.5057 | 0.7716 |
| 完整版随附的 B2 和 C | `code/output/` | 0.5166 | 0.7763 |

**复现现有论文时使用补充包的那一对。** 论文所写的内部基线 Sharpe 从 −1.80 提升至 +0.51，仍低于 DM2016 的 0.77。该输入下，复算的整张绩效表与随附 CSV 在保存的四位小数精度上一致。使用完整版输入也得到相同的策略排序。今后更新论文表格时，请在 PR 中写明所用的 B2/C 版本，并成对记录文件的 SHA-256。

## 样本外诊断与其他研究疑点

1. **设计脚本仍会显示包含样本外数据的波动率。** 在 `D_skewt_fixes.py` 中，`SHOW_OOS=False` 会让分期绩效表只显示设计期（1935–2009）和验证期（2010–2023）。脚本最后的 `Ann. vol % by decade` 却对全时段收益分组，所以标为 2020 的一行混合了 2020–2023 与 2024–2026 的观测。如果研究者参考该输出挑选变体，就可能提前利用样本外信息。单凭这行代码无法判断当时是否有人参考它，也无法据此判定交易权重使用了未来收益。**当前首版保留原脚本，此处尚未修复。** 后续修复可在关闭 OOS 时先把设计输入截到 2023 年末，再计算所有诊断，并用追加 2024 年后数据不会改变设计输出这一条件验证。
2. **选择时间线。** 论文称修正变体在查看其样本外表现前已经选定。原文件没有记录冻结选择的日期或提交。基础 Notebook I 同时说明团队此前在其他分析中已查看近期窗口。复现时应区分团队何时看到近期市场表现、何时选定修正变体，以及何时首次查看该变体的绩效。
3. **WML 基准标签。** 补充表的 `WML (constant weight)` 实际读取 `w_WML_realtime`，交易仓位经过实时波动率缩放。与 Notebook I 的固定 1 倍 WML 比较时，需要明确采用哪个基准。
4. **预测和持仓的日期。** 新增脚本在预测函数中取 `x_all[j-1]`，计算交易收益时再对仓位执行 `shift(1)`。应按“哪天观测、哪天预测、哪天持有”核对索引是否符合论文设定，当前没有据此调整公式。
5. **统计口径。** 年化收益使用日均收益乘 252。Sharpe 标准误采用独立同分布近似，配对收益差的 t 值未调整序列相关。最大回撤从窗口内的运行峰值计算，若首日亏损，应核对是否需要将初始净值 1 纳入峰值。八种变体中包含一个内部基线，描述修正方案数量时应保留这一区分。
6. **仓位文件的列。** 随附的 `D_variant_positions.csv` 比 OOS 脚本写出的八个变体多两列基准。八个共有变体的仓位已在浮点容差内核对一致。复现这份文件时应同时核对列名与数值。

## 首版仓库与本地运行

- `code/` 包含组合核算、策略、Skew-t 模型与验证脚本。新增评估位于 `evaluation_and_fix_2024-26/`。其文件名中的 D 指修正分析，完整版的 Notebook D 负责成本、对冲和容量。
- 完整数据链从 CRSP 经 Notebook A 构建 WML，由 B 和 C 生成两张日度表，再由新增脚本评估。两个新增脚本的 `OUT` 仍指向原贡献者电脑上的绝对路径。在自己的授权环境中复现时，需要核对脚本实际读取的目录，输出也会写入该目录。
- 原运行器会把结果写回已跟踪的 Notebook。回测后如需保留执行版，先在仓库外保存副本；提交前在编辑器里选择 **Clear All Outputs** 并保存，再检查 Git 差异中的正文、附件和输出。
- 日常从 `main` 拉取更新，按任务建分支并提交 PR。改动上游收益或模型时，请注明受影响的下游表格和复现所用输入。
