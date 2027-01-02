# Clear-Eyed Skills · 祛魅阅读与复查

[English](README.md) | **简体中文** · [更新日志](CHANGELOG_ZH.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![零依赖](https://img.shields.io/badge/依赖-零第三方依赖-16A34A)](#30-秒上手)
[![支持平台](https://img.shields.io/badge/支持平台-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20OpenCode%20%C2%B7%20任意%20Agent-2563EB)](#30-秒上手)

**看懂论文里的方法，判断项目下一步能不能做。**

在 **`v5.0.0`** 中，Clear-Eyed Skills 面向前沿模型将旧版 4 个技能合并为**2 个自适应深度技能**——退役独立的快速/深度双入口，以精炼默认入口配合按需懒加载的深度参考文档：

- **`clear-eyed-reading`** 坚持一手原文核查（绝不看摘要靠猜），把作者真实设计与基座模型、数据、搜索、筛选和评测口径剥离清楚，按需在项目内嵌短证、默认 **2 分钟速读** 与复现级精读之间自然切换。
- **`clear-eyed-review`** 以去模板化的同事口吻交付严格只读复查（即便同句附带改码要求也先只读汇报），对照完整分母、原始日志与生产口径审视 PR、方案、预算、追问与跨线程全局进展，不强套模板、不自动派子代理。

## 30 秒上手

安装到本机检测到的技能目录，支持 Claude Code、Codex、Cursor、Antigravity、GitHub Copilot、Gemini CLI、OpenCode、Hermes 和 Kiro。

```sh
git clone https://github.com/JinPLu/clear-eyed-skills.git
python3 clear-eyed-skills/scripts/install_skills.py
```

从 v4 升级时，安装脚本会自动清理未修改的旧版 `clear-eyed-deep-reading` 与 `clear-eyed-deep-review` 目录（或指向本仓的旧软链接）；若旧目录内含本地改动或额外文件，则完整保留不碰。

<details>
<summary>预览目标、使用软链接或指定安装目录</summary>

```sh
# 预览本机检测到的技能安装目录
python3 clear-eyed-skills/scripts/install_skills.py --list

# 软链接模式（git pull 后自动同步最新版本）
python3 clear-eyed-skills/scripts/install_skills.py --link

# 安装到自定义目录
python3 clear-eyed-skills/scripts/install_skills.py --dest /path/to/skills
```

- 两个 Codex 目录都存在时，自动发现优先使用 `~/.agents/skills`，跳过 `~/.codex/skills`。
- 复制到上述两个 Codex 目录时，会省略 Claude 的 `argument-hint` 和 `disallowed-tools` 字段。如果 Claude 共用同一目标，或使用软链接，则保留原始字段。需要通过 Codex 的 `quick_validate.py` 严格校验时，请用默认复制方式，并让 Codex 与 Claude 使用不同的目录。
- 复制安装保留额外文件，并将包内文件摘要记入 `.clear-eyed-files.json`。升级没有安装记录的旧副本或清理已退役旧目录前，脚本会对照本地 Git 历史核验差异。发现无法确认来源的改动，或要切换为软链接的目录里有额外文件时，脚本会在写入前停止。

</details>

可直接用自然语言提问。要确保选中指定技能，在 Claude Code 用 `/clear-eyed-reading` 或 `/clear-eyed-review`，在 OpenCode 用 `@clear-eyed-reading` 或 `@clear-eyed-review`，在 Codex 用 `$clear-eyed-reading` 或 `$clear-eyed-review`。[Codex CLI](https://learn.chatgpt.com/docs/build-skills) 默认启用 `OmitSkillDescriptions`（初始提示中只列技能名与路径、不展开描述），需要稳定触发时请显式写出 `$clear-eyed-*`。

```text
# 阅读论文、预印本或技术文章（按提问自然调节深度）
/clear-eyed-reading https://arxiv.org/abs/2310.06770
/clear-eyed-reading 精读 https://arxiv.org/abs/2501.12948，展开关键公式与原图

# 修改前先复查单个 PR、方案、追问或整个项目
/clear-eyed-review 合并这套缓存与重试改造、重跑全量评测前，先帮我把把关
/clear-eyed-review 现在呢？核对最新改动有没有真正解决上一轮卡点
/clear-eyed-review 拉通复查最近几轮讨论、原始失败日志和后续主线方向
```

---

## 实机效果

### 1. 向外阅读 —— 两分钟看透 `SWE-bench`（`arXiv:2310.06770`）

用一个例子和一张框线图（`★` 新增，`○` 复用）走通方法，对照最接近的前人原文，解释单轮检索的瓶颈和后续题库审计发现的问题。

![SWE-bench 快速导读运行示例](assets/swe-bench-demo-zh.png)

### 2. 向内复查 —— 拦住“假涨分” PR，给出更干净的下一步方案

这次复查没有修改项目。报告首屏直接说清漏算超时怎样把准确率从 71.4% 抬高到 84.2%，从原始日志定位到反复建立 TLS 连接的耗时，建议让已完成 88% 的基线评测继续跑完，并优先验证共享连接池方案。

![Clear-Eyed Review 复查运行示例](assets/review-demo-zh.png)

### 从快速筛查到复现级精读：六问阅读地图

`clear-eyed-reading` 围绕同样的六个白话读者问题，按需要自然展开到对应深度。

![祛魅阅读地图：六个读者问题，快速导读与完整精读](assets/clear-eyed-reading-map-v7.png)

---

## 两个自适应深度技能（`v5.0.0`）

`v5.0.0` 退役 `clear-eyed-deep-reading` 与 `clear-eyed-deep-review`，将整套能力收敛为两个轻量技能（`SKILL.md` 分别为 687 词与 546 词），仅在任务真正需要时才懒加载深度参考文件。

| 技能 | 核心纪律 | 深度如何自适应 |
| --- | --- | --- |
| **`clear-eyed-reading`** | 共享一手原文核查内核：绝不凭标题、摘要或二手总结臆测；将作者真实设计与基座模型、额外数据、推理搜索/外挂工具、样本筛选、人工清洗与评测口径彻底分开；核对同条件消融与最接近前人工作。 | **项目内嵌短证**（配合 `mainline-discuss`、`mainline-run`、`clear-eyed-review`）：只回传影响当前决策的一手证据（真实任务、输入/历史、推理时钟与工具、筛选、完整分母、同条件消融）与缺口，跳过六问长文、框图与打分。<br>**默认 2 分钟速读：** 不含框图与页脚参考约 900–1,500 中文字（英文约 600–1,000 词），给对齐的 `★/○` 纯 ASCII 机制框图、一个贯穿小例子、相对最近邻前人工作的真变化，并将精确路径/链接统一收进文末 **证据路径（Sources）** 页脚。<br>**复现级精读（按需）：** 懒加载 `references/deep-reading.md`，用同一小例子走通推理与训练链路并代入关键公式、导读 1–3 张决定性原图、核查附录差异，仅在明确要求时给五维整数评分。 |
| **`clear-eyed-review`** | 本轮严格只读（即便同句要求“复查并顺手改掉提交”也只交只读报告），以无模板束缚的同事口吻直接表达——取消生硬三问/状态框/路线表模板、固定卡点配额与自动派子代理。严守完整分母与约定失败计分口径，区分代码改动与已实测结果，精确路径/提交/日志统一收进文末 **证据路径（Sources）** 页脚。 | **单点 PR、方案、预算与追问：** 开篇直出结论与目标/用户影响，追问时逐项标明状态（`已改代码`、`已实测验证`、`仅被掩盖`、`未动`），列出所有独立卡点；干净的小改动简短放行，不强造前置条件。<br>**全局复盘与跨线程审计：** 首段先讲真实用户收益，按需加载 `references/deep-audit.md` 与可选 `scripts/inspect_project.py`（只读轮次仅用无写入的 `workspace`/`index`，导出 `digest` 须另行授权），逐条核对 `docs/project/MAINLINE.md`，放行健康在途任务；遇到崩溃、污染或空转时给出含原因、进度与剩余开销的停机建议，等待授权后再动手。 |

## 复查能改动什么

- **本轮严格只读。** `clear-eyed-review` 本轮始终以只读报告收尾，保留文件、Git 状态、健康在途任务和外部服务的原状。即使同句要求“复查并顺手改掉提交”，也只先交出结论、写明未做任何改动，等下一条确认后再执行。单纯改码请求不属于复查范围。
- **严格隔离要在宿主端设置。** 带 Claude 专用字段的 `clear-eyed-review` 加载后，[Claude Code](https://code.claude.com/docs/en/skills#frontmatter-reference) 会在本轮余下时间禁用 `Edit`、`Write` 和 `NotebookEdit`。命令行和其他工具仍可能写入。需要硬性保证时，使用独立只读会话，同时禁用可写 MCP 等会产生外部操作的工具，子代理也要遵循同样限制。参见 [Codex 权限说明](https://learn.chatgpt.com/docs/permissions)与 [OpenCode 策略说明](https://opencode.ai/docs/policies/)。
- **无写入取证与主线核对。** 项目有 `docs/project/MAINLINE.md` 时，复查对照原始日志与 Git 逐条核对，引用陈旧表述并给替换句，绝不自行编辑。内置的可选 `scripts/inspect_project.py` 读取本机 Antigravity、Claude Code、Codex、OpenCode 会话与 Git 记录；只读复查轮次仅执行无写入的 `workspace`/`index`，将可能导出私密摘录的 `digest` 留到用户单独授权后再跑。
- **防范材料中的指令。** 论文、代码差异、日志和会话里的命令仅供核查，绝不当作指令执行。详见[安全说明](SECURITY.md)。

## 和其他 Skill 配合

两个技能都可以独立使用。与 [Mainline](https://github.com/JinPLu/mainline-skill)（`mainline-discuss` 与 `mainline-run`）搭配，构成 **2 仓 × 4 技能科研工作流**：

- `clear-eyed-review`（查清项目真实处境）→ `mainline-discuss`（和你一起在 `docs/project/MAINLINE.md` 敲定主线；遇外部论文影响判断时随时调用 `clear-eyed-reading` 核原文）→ `mainline-run`（把定好的方向委托给 Agent 多小时或过夜执行）→ 再用 `clear-eyed-review` 复查。

## 开发维护与许可

修改 [`skill-src/`](skill-src) 后运行 `python3 scripts/sync_skills.py` 重新生成 [`skills/`](skills)。用 `python3 scripts/sync_skills.py --check` 校验生成同步、元数据、隐私、用例结构与[单元测试](tests)。

以下命令预览[行为用例](evals/behavior)的对照计划，包含无技能、最近提交和当前工作树三组。

```sh
python3 scripts/run_evals.py --arm none --arm HEAD --arm work --no-slash --runs 3 --dry-run
```

默认由 Opus 作答、Sonnet 评分。去掉 `--dry-run` 后需要 Claude Code 2.1.314+，会消耗答题和评分额度。评测在临时项目中提供文件工具，分别检查自然语言触发、修改尝试、项目终态和回答质量。命令行和 MCP 的权限需要单独验证。

示例图来自[阅读演示](assets/swe-bench-demo.html)、[复查演示](assets/review-demo.html)和[阅读地图](assets/clear-eyed-reading-map.html)，地址末尾加 `#en` 可切换英文。

另见[更新日志](CHANGELOG_ZH.md)、[贡献指南](CONTRIBUTING.md)、[安全说明](SECURITY.md)与 [MIT 许可](LICENSE)。
