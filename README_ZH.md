# 动量策略整合版：中文运行与交接说明

## 仓库结构（2026-11-29 重排）

- `src/p053/`：所有可复用代码（原来散在 `code/` 里的 .py 模块），`paths.py` 统一管理所有路径。
- `notebooks/`：A-K 十一本 notebook，文件名加了两位编号（01-11），按顺序运行。
- `tests/`：全部测试和账本核对脚本。
- `scripts/`：数据导入、源码打包和 skew-t 修复的独立脚本。
- `configs/config.yaml`：冻结策略和参数的记录；代码实际使用的仍是各 notebook 顶部的参数。
- `report/`：最终报告和幻灯片。
- `data/`（不上传）：CRSP、Fama-French，以及 `data/author_package/`、`data/baseline/`。
- `results/`（不上传，可随时重建）：所有输出表格、缓存、`results/reports/` 报告和 `results/validation/` 校验记录。

**从旧结构迁移：** 把本地的 `author_package/`、`baseline/` 移进 `data/`，把 `code/output/` 里的文件移进 `results/`。数据放在别处也可以，设置环境变量 `P053_DATA_DIR` 等即可（见 `src/p053/paths.py`）。

适用版本：`momentum_v1127_CX_originalH`。

准备课堂展示时，先读[七分钟五页讲稿](docs/PRESENTATION.md)。从 WML 和仓位时序讲起，用 I 报告扣费后的主结果，用 J 解释市场状态，最后用 K 说明执行成本。B/C 的模型细节和 D–H 的稳健性结果留给答辩。

**本版按要求直接使用原始 H 缓存，不包含自动重建逻辑。** 原表来自 11.16 ZIP 的 `results/H_turnover_monthly.csv`；缺文件时请从原包恢复。

本版已在本机 PyCharm 完整验证通过：A–K、两个独立探索脚本、八项测试／核验入口及 112 项基准数字比对全部通过，退出码为 `0`。H 原表运行前后的 SHA-256 完全一致。

本版将原始 11.16 数据包、main 的图表、BC-update 的 B/C 分析、ruocheng 的 J 分析和修复代码整合在一起，新增 K 的容量及执行成本研究。**主策略仍是月度更新 DM2016，选择规则不变；新增实验均为 exploratory。** 本文件按要求提供中文操作说明，代码、注释、研究报告和 CHANGELOG 继续使用英文。

## 1. 先分清拿到的是哪一种版本

| 版本 | 包含什么 | 第一次运行前要做什么 |
|---|---|---|
| 完整本地项目 | 代码、原始数据、作者包、基准文件及运行结果；当前电脑还配置了 `.venv` | 在 PyCharm 中打开整个项目目录，选择现有解释器 |
| GitHub 格式源码包 | 代码、测试、说明和已清空输出的 notebook | 在新的空目录解压，配置 Python 环境，再导入两个原始 ZIP |

GitHub 协作从团队确认的整合分支建任务分支，更新用 Pull 和 PR。本地 ZIP 交接仅用于获准的数据环境。请打开**解压后的项目根目录**，不要直接在 ZIP 中打开文件。`__MACOSX/` 下以 `._` 开头的文件是 macOS 元数据，不是真正的 notebook。

## 2. 当前电脑：在 PyCharm 中完整运行

1. 打开包含 `run_all.py`、`validate_all.py`、`src/` 和 `notebooks/` 的项目目录。
2. 项目解释器选择 `.venv/Scripts/python.exe`，已验证版本为 Python 3.12.14。
3. 运行配置选择 **Integrated validation**，点击运行；也可以右键 `validate_all.py` 运行。工作目录设为项目根目录。
4. 等待控制台出现 `INTEGRATED VALIDATION: PASS`，且进程退出码为 `0`。

`validate_all.py` 会依次运行：

- `run_all.py`：A–K 全部 notebook，以及两个独立探索脚本。
- 两个原有必需测试、图表测试、市场状态测试、两项新增测试、探索性修正测试及全量账本对账，共八项测试/核验入口。
- 与原始 11.16 结果进行 112 项净夏普、调整后 p 值及容量比对，容差为 `1e-8`。

运行时间主要花在 A 的原始数据核算。请等待结束，不要同时启动多个完整回测。只看到某一张表或某个测试通过，不代表完整验证已完成。

## 3. 其他电脑／只有源码包：先配置环境和数据

以下命令使用 Windows PowerShell；先切换到项目根目录。当前电脑已有可用环境时，无需重建。**其他电脑应创建自己的环境，不要直接搬用另一台电脑的 `.venv`。**

先准备 Python 3.12，再执行：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

在 PyCharm 中选择刚创建的 `.venv/Scripts/python.exe`。源码包不包含本地专用运行配置，直接右键 `validate_all.py` 即可运行，也可自行创建同名配置。

完整验证需要这两个原始压缩包：

1. `momentum_priority1_fixed_20261116.zip`：原始股票数据、作者复现数据、历史基准和部分缓存。
2. `evaluation_and_fix_2024-26-20261127T020703Z-1-001.zip`：补充提交的原始文件，用于复现检验。

将下面两个路径换成自己电脑上的实际路径，保留引号：

```powershell
.\.venv\Scripts\python.exe scripts/prepare_local_data.py --base "C:\path\momentum_priority1_fixed_20261116.zip" --supplement "C:\path\evaluation_and_fix_2024-26-20261127T020703Z-1-001.zip"
.\.venv\Scripts\python.exe validate_all.py
```

导入脚本不替换代码；相同输入会保留，遇到不同的同名输入会停止。若旧目录已改过数据或缓存，请新建版本目录导入，避免混用。Mac/Linux 将解释器路径换成 `.venv/bin/python`，其余 Python 脚本及参数相同。

## 4. 基准文件必须这样保留

| 文件 | 用途 | 是否会被正常回测覆盖 |
|---|---|---|
| `data/baseline/I_summary_20261116.xlsx` | 原始 11.16 结果快照，用于版本比对 | 不会 |
| `results/I_summary.xlsx` | 本次 Notebook I 生成的结果 | 会 |

两者用途不同。完整项目已保留基准；数据导入脚本会从**原始 ZIP 内的 `results/I_summary.xlsx`** 自动复制出带日期的基准文件。不要用重跑后的当前结果覆盖它，否则就失去了和旧版比较的意义。

原始行情和作者数据位于 `data/`、`data/author_package/`；正式分析统一读取本次 `results/` 中的 B2/C 文件。`provenance/original_submission/` 的旧 B2/C 仅用于复现原提交，不应替换正式输入。

## 5. 单独运行与查看结果

上游输出齐全后，只运行新增 K：

```powershell
.\.venv\Scripts\python.exe run_all.py --only K
```

其他 notebook 可将 K 换成 A–J。只复检已有输出时可用：

```powershell
.\.venv\Scripts\python.exe validate_all.py --skip-pipeline
```

这个选项**不会重新运行主流程**，其状态是 `PASS_USING_EXISTING_PIPELINE_OUTPUTS`，不能当作本版从头跑通的证明。正常接棒验证请运行不带此选项的 `validate_all.py`。

| 想查看什么 | 文件位置 |
|---|---|
| 实际运行状态、每步退出码和耗时 | `results/validation/validation_status.json` 及同目录日志 |
| 相比 11.16 的 112 项数字变化 | `results/validation/key_metric_comparison.csv` |
| 整合与验证报告 | `INTEGRATION_REPORT.html` |
| 各 notebook 已执行报告 | `results/reports/Notebook_A_corrected.html` 至 `Notebook_K_corrected.html` |
| 新增两项分析的汇总表 | `results/K_summary.xlsx` |
| 容量敏感性 | `results/K_capacity_sensitivity.csv` |
| 全部 216 个执行成本情景 | `results/K_execution_cost_sensitivity.csv` |
| 新实验预先记录的假设 | `docs/execution_protocol.json` |
| 本版更改与核心结果 | `CHANGELOG.md`、`docs/RESULTS.md` |

H 直接读取原始 11.16 ZIP 提供的 `results/H_turnover_monthly.csv`，不会自动生成或重算。缺少此文件会立即报错，请从原包复制恢复；源码包的数据导入脚本也只复制这张原表。原表的压缩包内路径、大小与 SHA-256 记录在 `provenance/H_original_input.json`。改变数据或模型参数后，应另存新版本并检查相关缓存；H 输入仍需明确提供。其他 notebook 的正常结果输出不受这项要求影响。

## 6. 新增分析怎样解读

- **容量敏感性**：比较 5%／10%／20% ADV 参与率，以及 1／3／5 日交易期限。固定订单和流动性时，容量随假设成比例变化，不代表市场流动性实际改善。
- **执行成本比较**：所有方案使用同一月末决策，从下一交易日开始执行，比较集中 1 日与分批 3／5 日。
- 相同交易量的固定费率成本不因分批而减少；临时冲击成本的下降取决于未校准的模型系数。系数 `0.5` 等是情景假设，不是原始数据中已经测得的事实。
- 成本表披露可定价订单覆盖率和成交量约束下的可完成比例；尚未估计延期损益、永久冲击和借券可得性。不得据此宣称净夏普已提高或替换主结论。

## 7. 接棒、修改和上传

1. 从整合分支开任务分支。改研究计算时运行完整验证；改讲稿时核对引用的输出、比较口径和数字。
2. 查看 112 项指标对比；若数字改变，在英文 `CHANGELOG.md` 写明原因和变化量。
3. 在 PR 中记录实际发现、复核范围及未覆盖的检验。
4. 新尝试标为 exploratory，不看完结果后改主策略选择规则。
5. 代码、注释、研究报告和 CHANGELOG 保持英文；本中文 README 是按要求额外提供的操作指引。

上传前导出源码包，例如：

```powershell
.\.venv\Scripts\python.exe scripts/make_source_bundle.py --output "..\momentum_upload_v2"
```

请选择尚不存在的输出目录；已有同名目录／ZIP 不会被覆盖。导出包沿用 GitHub 的目录形式，包含代码、测试、中英文 README 和说明文档，并清空 notebook 输出及附件。数据、作者包、基准 Excel、结果、缓存、解释器和 IDE 配置保留在本地。

交给下一位时，请说明交付的是**完整项目**还是**源码包＋两个原始 ZIP**，并提供对应的验证状态及 CHANGELOG。不要直接把带大量输出的本地 notebook 提交到 GitHub。
