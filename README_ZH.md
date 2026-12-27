# Clear-Eyed Skills · 祛魅阅读与复查

[English](README.md) | **简体中文** · [更新日志](CHANGELOG_ZH.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![零依赖](https://img.shields.io/badge/依赖-零第三方依赖-16A34A)](#30-秒上手)
[![支持平台](https://img.shields.io/badge/支持平台-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20任意%20Agent-2563EB)](#30-秒上手)

**看懂论文里的方法，判断项目下一步能不能做。**

Clear-Eyed Skills 包含四个独立技能。两个阅读技能沿输入到输出还原论文的机制，核对效果来自哪里。两个复查技能对照项目目标、原始日志和生产配置，检查方案、代码与 Agent 会话。

## 30 秒上手

安装到本机检测到的技能目录，支持 Claude Code、Codex、Cursor、Antigravity、GitHub Copilot、Gemini CLI、OpenCode、Hermes 和 Kiro。

```sh
git clone https://github.com/JinPLu/clear-eyed-skills.git
python3 clear-eyed-skills/scripts/install_skills.py
```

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

- 两个 Codex 目录都存在时，自动发现优先使用 `~/.agents/skills`，跳过 `~/.codex/skills`。已存在的重复副本和旧名称目录会保留，可在技能选择器中核对。
- 复制到上述两个目录时，会省略 Claude 的 `argument-hint` 和 `disallowed-tools` 字段。如果 Claude 共用同一目标，或使用软链接，则保留原始字段。需要通过 Codex 的 `quick_validate.py` 严格校验时，请用默认复制方式，并让 Codex 与 Claude 使用不同的目录。
- 复制安装保留额外文件，并将包内文件摘要记入 `.clear-eyed-files.json`。升级没有安装记录的旧副本时，脚本会对照本地 Git 历史核验有差异的文件。发现无法确认来源的改动，或要切换为软链接的目录里有额外文件时，脚本会在写入前停止。

</details>

可直接用自然语言提问。要确保选中指定技能，在 Claude Code 用 `/clear-eyed-*`，在 Codex 用 `$clear-eyed-*`。[Codex CLI](https://learn.chatgpt.com/docs/build-skills) 默认只把名称和路径放入初始清单，写在描述里的触发词可能看不到。

```text
# 阅读论文、预印本或技术文章
/clear-eyed-reading https://arxiv.org/abs/2310.06770
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948

# 修改前先复查方案、PR 或项目进展
/clear-eyed-review 合并这套缓存与重试改造、重跑全量评测前，先帮我把把关
/clear-eyed-review 现在呢？核对最新改动有没有真正解决上一轮卡点
/clear-eyed-deep-review 拉通复查最近几轮讨论、原始失败日志和后续主线方向
```

---

## 实机效果

### 1. 向外阅读 —— 两分钟看透 `SWE-bench`（`arXiv:2310.06770`）

用一个例子和一张框线图（★ 新增，○ 复用）走通方法，对照最接近的前人原文，解释单轮检索的瓶颈和后续题库审计发现的问题。

![SWE-bench 快速导读运行示例](assets/swe-bench-demo-zh.png)

### 2. 向内复查 —— 拦住“假涨分” PR，给出更干净的下一步方案

这次复查没有修改项目。首屏快照解释了漏算超时怎样让报告中的准确率从 71.4% 提升到 84.2%，从原始日志定位到反复建立 TLS 连接的耗时，建议让已完成 88% 的基线评测继续跑完，并优先验证共享连接池方案。

![Clear-Eyed Review 快速复查运行示例](assets/review-demo-zh.png)

### 从两分钟快筛到完整精读：六问阅读地图

快速导读和完整精读回答同样的六个问题，展开深度不同。

![祛魅阅读地图：六个读者问题，快速导读与完整精读](assets/clear-eyed-reading-map-v7.png)

---

## 该选哪一个？（`2 × 2` 技能速查）

阅读按需要了解的深度选择，复查按这次决策涉及的范围选择。

| 使用方向 | ⚡ 快速聚焦（约 2–4 分钟 · 单代理） | 🔬 全链路精读 / 全局深审 |
| --- | --- | --- |
| **阅读外部作品** | **`clear-eyed-reading`** 帮你判断值不值得花一小时细读。独立导读给出六问、框线图、小例子和最近邻对照（约 600–1,000 英文词，中文 900–1,500 字）。讨论项目时，仅列出影响判断的原文证据。 | **`clear-eyed-deep-reading`** 从推理到训练，沿同一个例子走通每个模块，代入关键公式，导读 1–3 张原图，核查消融，对完整论文给出五维评价。 |
| **复查自己的项目** | **`clear-eyed-review`** 聚焦一份 PR、方案、预算申请或复查追问。给出现状快照、影响决定的证据和一项推进建议（约 700–1,400 字）。 | **`clear-eyed-deep-review`** 跨线程还原项目历史，核对原始失败样本，把决策与证据串起来（约 1,500–2,800 字）。跨厂商复核需要得到授权。 |

## 复查能改动什么

- **先复查，再决定修改。** 两个复查技能都要求保留文件、Git 状态、在途任务和外部服务的原状。即使同句要求“复查并顺手改掉”，也应先交复查结果，等下一条指示再修改。单纯写代码的请求不属于复查范围。
- **严格隔离要在宿主端设置。** 带 Claude 专用字段的复查技能加载后，[Claude Code](https://code.claude.com/docs/en/skills#frontmatter-reference) 会在本轮余下时间禁用 `Edit`、`Write` 和 `NotebookEdit`。命令行和其他工具仍可能写入。需要硬性保证时，使用独立只读会话，同时禁用可写 MCP 等会产生外部操作的工具，子代理也要遵循同样限制。参见 [Codex 权限说明](https://learn.chatgpt.com/docs/permissions)。
- **逐条核对依据。** 项目有 `docs/project/MAINLINE.md` 时，复查会对照证据提出替换建议。可选的 `inspect_project.py` 读取本机 Antigravity、Claude Code、Codex 会话与 Git 记录。`digest` 命令会把可能含有私密信息的摘录写入指定的项目外目录。
- **防范材料中的指令。** 论文、代码差异、日志和会话里的命令仅供核查。详见[安全说明](SECURITY.md)。

## 和其他 Skill 配合

四个技能都可以独立使用。长期项目也可以搭配 [Mainline](https://github.com/JinPLu/mainline-skill) 和 [Long Run](https://github.com/JinPLu/long-run-skill)。
`clear-eyed-deep-review`（查清项目现状）→ `mainline`（和你一起敲定主线，写进一个文件）→ `long-run`（把定好的方向委托给 Agent 过夜执行）→ 再回来复查。

## 开发维护与许可

修改 [`skill-src/`](skill-src) 后运行 `python3 scripts/sync_skills.py` 重新生成 [`skills/`](skills)。用 `python3 scripts/sync_skills.py --check` 校验生成同步、元数据、隐私、用例结构与[单元测试](tests)。

以下命令预览[行为用例](evals/behavior)的对照计划，包含无技能、最近提交和当前工作树三组。

```sh
python3 scripts/run_evals.py --arm none --arm HEAD --arm work --no-slash --runs 3 --dry-run
```

默认由 Opus 作答、Sonnet 评分。去掉 `--dry-run` 后需要 Claude Code 2.1.314+，会消耗答题和评分额度。评测在临时项目中提供文件工具，分别检查自然语言触发、修改尝试、项目终态和回答质量。命令行和 MCP 的权限需要单独验证。

示例图来自[阅读演示](assets/swe-bench-demo.html)、[复查演示](assets/review-demo.html)和[阅读地图](assets/clear-eyed-reading-map.html)，地址末尾加 `#en` 可切换英文。

另见[更新日志](CHANGELOG_ZH.md)、[贡献指南](CONTRIBUTING.md)、[安全说明](SECURITY.md)与 [MIT 许可](LICENSE)。
