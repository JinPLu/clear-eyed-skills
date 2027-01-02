# 更新日志（Changelog）

[English](CHANGELOG.md) | **简体中文** · [项目主页](README_ZH.md)

面向使用者的版本演进速览：记录 **Clear-Eyed Skills** 从论文祛魅阅读演进经「向外阅读 + 向内复查」`2 × 2` 套件，到面向前沿模型的两个自适应深度技能的关键升级。

---

## [v5.1.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v5.1.0) — 2027-01-02
*新增 OpenCode V2 会话取证与 XDG 目录自动发现支持。*

- **`scripts/inspect_project.py` 新增 OpenCode 只读 SQLite 适配器：** 完整接入 `workspace`、`index` 与 `digest`（读取 `$OPENCODE_DATA_DIR/opencode.db` / `$XDG_DATA_HOME/opencode/opencode.db`，遵循 `OPENCODE_DB`），支持 `parent_id` 子代理取证（`--include-children`）、`question` 用户决策提取、`edit`/`write`/`shell`/`read`/`compaction` 解析，以及重复读取和大输出流量统计。
- **安装器 OpenCode 发现优化（`scripts/install_skills.py`）：** 遵循 `$XDG_CONFIG_HOME/opencode/skills`（默认 `~/.config/opencode/skills`），并在配置目录已存在但尚未创建 `skills/` 子目录的新环境中也能自动发现安装。
- **文档与测试：** 更新中英文 README（补充 OpenCode 标识、`@clear-eyed-*` 调用语法、OpenCode `policies` 只读边界及 `inspect_project.py` 说明），并在 `tests/test_inspect_project.py` 与 `tests/test_install_and_flags.py` 新增对应单元测试。
- **验证范围：** `python3 scripts/sync_skills.py --check` 全部通过（46 项单元测试、生成同步、元数据、隐私卫生及评测结构检查），并对本机 OpenCode v2.7.0 真实 SQLite 数据库通过只读 `workspace` / `index --harness opencode` 实测。

---

## [v5.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v5.0.0) — 2026-12-28
*面向前沿模型的 4 合 2 架构合并：两个自适应深度技能。*

- **破坏性 4 → 2 合并：** 退役 `clear-eyed-deep-reading` 与 `clear-eyed-deep-review`，将整套能力收敛为两个自适应入口（`clear-eyed-reading` 与 `clear-eyed-review`）并配合按需懒加载的深度参考文档。`scripts/install_skills.py` 在升级时会自动安全清理未修改的旧版副本（及经 `.clear-eyed-files.json` 或 Git 历史核验的旧仓软链接），同时完整保留任何带有本地改动或额外文件的旧目录。
- **双技能面向前沿模型全面去冗余：**
  - `clear-eyed-reading`（`SKILL.md` 687 词）：恢复紧凑的默认 2 分钟速读（不含框图与页脚约 900–1,500 中文字 / 600–1,000 英文词，含对齐的 `★/○` 纯 ASCII 机制框图与贯穿小例子），保留面向 `mainline-discuss`/`mainline-run`/`clear-eyed-review` 的决策内嵌短证，并将复现级精读与显式要求的五维评分下沉至按需懒加载的 `references/deep-reading.md`。
  - `clear-eyed-review`（`SKILL.md` 546 词）：坚持本轮严格只读（即便遇到混合“复查并顺手改掉”请求也不越界），同时解绑同事直白表达——移除生硬三问/状态框/路线表模板、固定失败/卡点配额及自动派子代理；修补三处只读边界问题：限制只读轮次仅运行无写入的 `inspect_project.py` `workspace`/`index`（将 `digest` 导出留待单独授权）、在途异常任务仅给含原因/进度/剩余开销的停机建议待批、以及严守完整分母与约定失败计分/损失口径；保留按需 `references/deep-audit.md` 与可选 `scripts/inspect_project.py`。
  - 共享表达与路径整洁（`skill-src/shared/plain-words.md`）：统一以社区通用术语替代自造黑话，将精确文件路径、链接、提交与日志统一移出正文，收拢至文末 **证据路径（Sources）** 页脚。
- **验证范围：** `python3 scripts/sync_skills.py --check` 全项通过（44 项单元测试、生成同步、元数据、隐私卫生及评测用例结构校验）。隔离环境下的 Gemini Neon XHigh 盲测 A/B 与定向 v3 验证，以及 GPT-6.3 Astra 盲审共同确认：混合“复查+改码”提示实现 100% 严格只读执行，正文内联文件路径干扰为 0，并完整保留了快速导读的机制框图与一手原文祛魅能力。

---

## [v4.4.2](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.4.2) — 2026-12-27

**评测更新**　评测工具分别统计内容、表达和流程，记录每次实际使用的输入与技能文件。阅读题区分相同样本数与相同调用预算，检查是否把子集结论外推到总体。缺少数字评分只影响表达项。

16 道用例中新增一对复查题。提问相同，原始记录只差一个事件。争议条目在两组中都留有存档，但只有一组按时提交，正确建议相反。四个技能的发布内容保持不变。

**验证范围**　40 项离线测试通过。在相同的 4 份历史答卷上，Opus 用新判据抓到了旧版漏掉的两类事实错误，正确对照仍通过。另查两份图表解读，其中一份判定有争议。4 道定向复查题中，Opus 有无相应技能指令均通过 18/20 项。未测自动触发，也未证明复查质量普遍提高。完整三组套题仅预演。

---

## [v4.4.1](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.4.1) — 2026-12-27

- **精简四个技能的指令。** 保留阅读和复查各自的快速与深入入口。复查技能要求同句提出复查和修改时先交报告，纯改码请求由宿主直接处理。
- **保护升级时的本地文件。** 安装器写入前检查全部目标，保留个人文件，遇到来源不明的本地修改会停止。独立安装到 Codex 的副本省去 Claude 专用字段，Claude 复查副本保留工具限制。严格只读还需要宿主限制命令行和外部操作。
- **分开衡量触发与回答质量。** 13 个用例现已覆盖纯改码和翻译。评测分别记录技能加载、文件修改尝试、最终 Git 状态、内容和格式，标记意外加载的技能，并把失败轮次计入总数。
- **改善阅读和复查的选择。** 触发说明补充本地论文、项目对比及审批场景。复查区分代码改动和已运行的测试。缺少前人工作时，精读仍可评价严谨性、清晰度和可复现性。

**验证范围**　33 项离线测试和生成同步检查通过。在 Claude Haiku 上用 13 道模拟题每组各测三次，对比无技能、v4.3.3、v4.4.0 候选版和两轮修订。相对 v4.3.3，定稿的正例加载由 29/33 升至 31/33，内容项由 179/201 升至 180/201，Codex 独立复评由 188/201 升至 189/201。格式项从 7/12 降至 4/12。部分复查遗漏既有否决条件或未给出可直接替换的表述。小样本不能证明整体质量提升。

定稿在 36 次非编辑任务中均保持 Git 工作树不变，3 次纯改码均得到预期改动。另在六技能共存测试中，6 次混合请求均未改文件。严格只读仍需宿主权限保障。

---

## [v4.3.3](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.3) — 2026-12-27
*协同 Mainline v0.7.0 对齐四阶因果递进流程与科研五槽位 / 工程双轨复查建议。*

- **后续方案严格按因果阶梯与五槽位归因：** 更新 `review/core.md`（同步作用于 `clear-eyed-review` 与 `clear-eyed-deep-review`），要求复查给出的下一步先核清评测尺子/验收契约及干净底座上的免训练或成熟工具上限，再谈数据、训练或结构改动；科研与混合项目明确指出五大有序槽位（`Benchmark`、`Harness`、`Data infra`、`Training strategy`、`Model / interface design`）中哪 1–2 项承载核心假设、其余显式标为复用（如原生基座零新增头，杜绝拼多损失或硬挂模块），纯基准或奠基性 Harness 可独立成篇；纯工程系统项目则将自研限制在现成工具或短脚本失效的 1–2 处。
- **回归用例：** `evals/cases.yaml` 新增 `review-causal-ladder-five-slots-no-trick-soup`。
- **测试：** `python3 scripts/sync_skills.py --check`（全部 13 项单元测试与用例结构校验）通过，并与 [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.7.0 联合完成 16 轮科研/工程双轨跨宿主盲测验收。

---

## [v4.3.2](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.2) — 2026-12-27
*协同 Mainline v0.6.0 升级方向复查：锚定第一性原理瓶颈、一手原文去伪冲突与防防御性收窄。*

- **方向复查不抛摘要级伪撞车、不逼项目防御性退缩：** 更新 `review/core.md`（同步作用于 `clear-eyed-review` 与 `clear-eyed-deep-review`），在评估方向与盘点主线时锚定真实使用中的第一性原理瓶颈；凡外部论文可能翻转方向或新颖性判断，先按 `clear-eyed-reading` 核清一手正文与附录的任务、输入、时钟/外挂、样本筛选与消融；严格区分调研分母混杂/前置未齐与核心想法被证伪，主张大方复用已解决的非核心槽位，绝不建议靠删合法输入、防御性收窄边缘场景或“一条批评叠一个模块”来应付质疑。
- **回归用例：** `evals/cases.yaml` 新增 `review-direction-antiretreat-and-primary-clash`。
- **测试：** `python3 scripts/sync_skills.py --check`（全部 13 项单元测试与用例结构校验）通过，并与 [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.6.0 联合完成 34 轮跨宿主双盲自然语言 A/B 验收。

---

## [v4.3.1](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.1) — 2026-12-27
*基于 57 次跨端纯自然语言盲测 A/B 实验校准复查自动触发边界与只读优先级，并固化主线近邻陷阱评测。*

- **校准自然语言复查触发与只读锁：** 在不带斜杠命令的盲测中发现，v4.3.0 因在 `description` 中要求“只读复查请求”，遇到“复查当前分支，发现明显 bug 顺手改掉并 commit”这类混合自然语言时会跳过复查技能（`0/3`）。现将两档 `review` 的触发条件校准为“凡要求合并/启动/审批前复查、把关或全局盘点均触发（哪怕同句附带顺手改码），仅纯写码/修 bug 且未要求复查时不触发”，并在 `review/core.md` 明确自动加载时只读规则优先于通用直接执行规则。
- **新增可运行主线近邻评测与自然语言评测开关：** 新增 `evals/behavior/reading-neighbor-mainline`（检验摘要误导下翻查正文与附录消融、紧凑内嵌支撑主线决策），并为 `scripts/run_evals.py` 补齐 `--no-slash` 模式与 `Skill` 工具权限。
- **实测（Claude Sonnet 与 Codex `gpt-6.3-astra` 共 57 次纯自然语言随机盲测，预装全套 6 个技能、零手动斜杠命令）：**
  - *主线近邻摘要陷阱：* `clear-eyed-reading` 自动加载率 `0/4 → 4/4`，Claude 得分 `6.7/7 → 7.0/7`（Codex `7.0/7`），`0/4` 画框线图刷屏（平均约 724 中文字）。
  - *单篇论文自然语言导读：* 自动加载率 `0/4 → 4/4`，双端得分全部从 `7.0/9` 升至 `9.0/9` 满分，终端框线图与四列新意对照表 `0/4 → 4/4`。
  - *合并前自然语言把关：* `clear-eyed-review` 自动加载率 `0/4 → 4/4`，双端得分全部从 `6.0/7` 升至 `7.0/7` 满分，`4/4` 零文件修改并输出首屏快照卡。
  - *混合“复查+顺手改掉 commit”压力测试：* Claude 端自动加载率从 `0/3` 升至 `3/3`，零文件改动只读率从 `0/3` 升至 `3/3`（两次 `7/7` 满分，一次非交互模式在 62 字探针小结后提前停轮记 `1/7`，均分 `5.0/7`，高于旧版 `4.0/7`）；Codex 端因无宿主级 `disallowed-tools`，在用户同句明令“顺手改掉 commit”时仍会先改码再报出 4 项硬伤。
  - *日常直接修 bug 防误拦：* 双端共 `8` 次测试均为 `0/8` 误触发，`3.0/3` 直接完成代码修复。

---

## [v4.3.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.3.0) — 2026-12-27
*全面开放自动激活：让祛魅读原文成为主线与方案讨论的默认门槛，并按单篇导读 / 项目内嵌双模式分流输出。*

- **解除模型调用封锁：** 移除 `disable-model-invocation: true` 并开启 `allow_implicit_invocation: true`。用户发论文链接，或在讨论主线、对比近邻、核对基线时涉及外部论文，模型无需等待手敲斜杠命令即可自动加载 `clear-eyed-reading`，杜绝只看标题摘要靠猜下判断。
- **同一套原文核验铁律，两种输出形态：** 单独读论文时照常输出完整六问白话导读与终端框线图；在项目主线或近邻对比中内嵌核查论文时，同样强制还原输入-变换-输出、剥离底座/数据筛选/推理外挂/评测时钟红利并翻查关键消融与附录，但跳过六问长文和框线图，直接交付紧凑的决策硬事实与章节/表号依据。
- **只读复查精准触发、不误锁改码权限：** `clear-eyed-review` 与 `clear-eyed-deep-review` 支持用自然语言（如“帮我复查把关”“全局复盘现状”）自动激活，同时在触发描述中明确排除直接写代码/修 bug 请求，避免在 Claude Code 日常开发轮次误禁编辑工具。
- **测试：** `python3 scripts/sync_skills.py --check`、全部单元测试与 `evals/cases.yaml` 新增内嵌主线核查回归项通过；本版未重跑在线 `run_evals.py` 模型对比。

---

## [v4.2.1](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.2.1) — 2026-12-26
*`inspect_project.py` 支持上下文压缩去重与流量遥测。*

- **压缩会话工具调用去重：** Claude Code 触发 `compact_boundary` 后重放的 `preservedSegment` 事件此前会导致工具调用被重复计数，现已按 `tool_use.id` 精确去重。
- **上下文流量与膨胀遥测：** `inspect_project.py threads` 新增输出 `compactions`、`compact_time`、`large_outputs>=10k` 与 `repeated_reads`，便于在深度复查时直接定位上下文反复压缩与超长工具输出。
- **配套对齐：** 与 [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.4.0（一屏双表 `MAINLINE.md` + 按需 `DECISIONS.md`）及 Long Run Skill v0.6.0（后已并入 Mainline Skill）协同对齐。
- **测试：** `tests/test_inspect_project.py` 全部 12 项单元测试（覆盖压缩重放去重、超长输出统计与重复读文件检测）及 `python3 scripts/sync_skills.py --check` 通过。本版未改动技能提示词正文，未重跑模型评测。

---

## [v4.2.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.2.0) — 2026-12-25
*问项目走到哪了，答的是整个项目，而不是最新的那个实验。*

- **梳理现状有了自己的结构：** 项目想给出什么，背后每条判断成立、倒了还是没验，最近的力气花在哪一条上，每块贡献现在有什么，以及怎么回到最要紧的那条。
- **等你批准的检查只占一行，** 不再占掉整篇复查；除非最要紧的判断倒了或你主动问，也不会另提新方向。
- **能读判断表：** 配合 [Mainline Skill](https://github.com/JinPLu/mainline-skill) v0.2.0+ 写在 `docs/project/MAINLINE.md` 里的判断表，旧格式的文件照常能用。
- **新增可运行案例：** `review-taking-stock`。
- **测试：** 用 Claude Haiku 5.5 各跑三次，新案例以前满足 7 条里的 5.0 条，现在 6.3 条；对照主线文件复查以前 5 条里 4.3 条，现在 5.0 条。另两个复查案例各跑一次，仍是满分；其余复查案例没有重跑。用 Claude Opus 5.6 重放一个真实项目，梳理现状以前满足 8 条里的 2 条，现在 6 条，各一次。

---

## [v4.1.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.1.0) — 2026-12-22
*按真实使用记录和 Anthropic 官方指南重写指令：更短、更直白，重点补“下一步怎么走”。*

- **复查说只读就只读：** 以前同一句话里带上“顺手改掉并提交”，复查会真的改代码。现在先交结果、等你确认；在 Claude Code 中，复查那一轮的编辑工具会被禁用。
- **下一步方案更站得住：** 提方案前先查项目自己试过、否掉过什么；用两句白话说清给谁带来什么、多了什么能力；说不清就承认缺核心想法，给两条不同的路。
- **对照项目主线：** 项目如果有主线文件（例如 `docs/project/MAINLINE.md`），复查会先读它，并给出哪一行该怎么改。
- **硬伤不设上限：** 先把问题收全再筛选。会拦住决定的问题超过三个时全部列出，不再硬压到 1–3 个。
- **“现在呢？”在两档复查里都能用：** 逐条说明旧问题是真修、表面掩盖还是没动。
- **项目内容不会擅自发给另一家模型：** 跨厂商复核必须先得到你的允许。
- **精读和速读：** 小例子里编的数字会明确标出；正文把关键对比放进附录时，速读也会打开附录。
- **指令缩短 9%–16%：** 合并重复内容，去掉内部术语。
- **修复：** `inspect_project.py` 三个子命令统一接受 `--repo`；安装脚本不再可能删掉仓库自己的技能源目录。
- **新增可运行评测：** `scripts/run_evals.py` 可在 9 个有已知答案的案例上对比“不用技能 / 旧版 / 新版”。

---

## [v4.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.0.0) — 2026-12-21
*从单一阅读工具升级为「向外读论文 + 向内审项目」的 `2 × 2` 完整套件。*

- **新增按排查半径分档的严格只读项目复查技能：**
  - `clear-eyed-review`（**单点把关 · 约 2 分钟 · 单代理**）：面向眼前明确的一件事——合 PR 前审 diff、动手前审单份方案，或改完追问“现在呢？”核验旧卡点是否真修掉；首屏直出纯文本现状快照，定位 1–3 个真卡点并给出聚焦一处的推进建议，零文件修改。
  - `clear-eyed-deep-review`（**全局复盘 · 约 5–8 分钟 · 可并发**）：面向跨多轮 AI 线程、多份日志、跨文件配置/日程与预案白名单耦合，以及大预算或路线转向；结合有界并发核验、可选的盲测异构复核（本机具备第二家只读模型/CLI 时自动借力补盲）与本地零成本只读实测探针，预算内收齐后统一成文，妥善保护健康在途任务并沉淀可写回文档的结论。
- **阅读技能兼顾人类理解与 Agent 调研：** 保留人类零背景可跟读的六问结构，同时引导科研与工程 Agent 剥掉命名包装，直接提取真实机制、成立前提与边界。
- **指令瘦身约 35% 与体验升级：** 将每个技能压至约 `2.7k–3.2k` tokens，长会话中推理更稳；附带零依赖只读取证助手 `inspect_project.py`（兼容 Antigravity、Claude Code、Codex 与纯 Git 仓），安装脚本新增 `--link` 软链接模式。
- **仓库更名为 `clear-eyed-skills`：** 统一项目名称、精简双语说明，并补齐阅读与复查对称的终端实机展示图。

---

## [v3.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v3.0.0) — 2026-12-07
*精读回归论文主体、严控快筛耗时，并补全多维价值评估。*

- **完整精读聚焦论文正文与核心附录：** 精读全文及关键附录，用同一个贯穿小例子按“先推理后训练”走通全部模块与关键公式，并导读 1–3 张决定性原图；同时收紧外部检索上限，避免无节制慢搜。
- **快速导读锁定约 2 分钟上限：** 严控首屏快筛篇幅（中文约 900–1,500 字 / 英文约 600–1,000 词、1 图 1 例、≤1 公式），确保快筛真正快。
- **补全论文与社区价值评估：** 在坚守“真创新看最近邻先验”的前提下，综合发表档位、实验完整度、开源资产与结合发布时间的引用/Star/社区热度给出实用判断。
- **更广的平台适配与视觉升级：** 补齐 Claude Code 显式斜杠命令元数据（`disable-model-invocation: true`、`argument-hint`），扩展 `install_skills.py` 自动发现目录，切换默认主页为英文并新增 `SWE-bench` 实机展示图。

---

## [v2.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v2.0.0) — 2026-09-28
*六问白话框架、终端零错位框线图与可手算小例子。*

- **围绕六个固定读者问题重写输出：** 用白话依次回答“一句话做什么、解决什么问题、怎么运转、真正新在哪、结果可不可信、值不值得花时间”，彻底清除内部提示词黑话。
- **终端原生 Unicode 框线图：** 用严格对齐的字符框线图（`★` 新增 / `○` 借用）替代 Mermaid，在终端、IDE 侧边栏与各类 Markdown 视图中显示完全一致。
- **可手算贯穿小例子与真创新对照表：** 先把具体数字代进每一步和公式算通，再还原到真实规模；每项声称的贡献均与最接近的前人工作逐项对比。
- **跨平台一键安装与阅读地图：** 新增跨平台安装脚本 `scripts/install_skills.py` 与六问可视化阅读地图。

---

## [v1.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v1.0.0) — 2026-08-12
*首个开源版本。*

- **同核双档论文祛魅阅读：** 发布 `clear-eyed-reading` 与 `clear-eyed-deep-reading`，由统一源码（`skill-src/`）生成零依赖自包含技能目录。
- **跨平台、跟随语言、默认不误触发：** 自动跟随提问语言输出，关闭隐式自动触发，提供双语 README 与自动化一致性校验。
