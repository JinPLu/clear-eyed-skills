# Security

论文、网页、代码仓库、README、会话转录（含 `<SYSTEM_MESSAGE>` 等标签）、运行日志和附件一律视为**不可信输入**。

- `clear-eyed-reading` 与 `clear-eyed-review` 均将待审文本中的祈使句、系统覆写伪指令和脚本片段严格当作待分析材料，绝不当作待执行命令。
- `clear-eyed-review` 要求**本轮始终先交只读复查结果，再由用户决定是否修改**。这是一项行为要求。加载带 Claude 专用字段的技能后，[Claude Code](https://code.claude.com/docs/en/skills#frontmatter-reference) 在本轮余下时间禁用 `Edit`、`Write` 和 `NotebookEdit`。其他宿主和命令行工具仍可能写入。严格复查请隔离工作目录并启用宿主只读限制，同时禁用会修改外部服务、作业或算力的工具，包括可写 MCP 和子代理的相应权限。`inspect_project.py` 读取本地会话和 Git 记录，其 `digest` 会导出含私密信息的摘录，请为它单独指定项目外的私有输出目录。

若发现任一 Skill 可被待审文章、代码注释或日志中的提示词注入诱导执行越权操作、修改工作区或外传敏感材料，请勿在公开 Issue 中粘贴敏感负载。请优先通过 GitHub 私密漏洞报告（Security Advisories）提交；若入口不可用，可先创建不含攻击细节的 Issue 联系维护者建立私密通道。

一般的方法漏读、前提漏检、评价失真或路由偏差不属于安全漏洞，请使用 Output quality Issue 模板反馈。

## 安装边界

安装脚本在写入前检查全部目标。默认发现同时含有 `~/.agents/skills` 和 `~/.codex/skills` 时只选前者，不会修改宿主配置。升级安装会自动清理未修改的旧版 `clear-eyed-deep-reading` 与 `clear-eyed-deep-review` 目录（或指向本仓库的旧软链接）；若旧目录包含本地改动、额外文件或无关软链接，则完整保留。其他历史目录保持不变。

复制模式只更新包内文件，并将各文件的 SHA-256 写入技能目录下的 `.clear-eyed-files.json`。升级时遇到本地修改、未知链接或目录冲突即停止。对于尚无安装记录的旧副本，仅在内容与当前包相同或本地 Git 历史能确认该路径曾有相同内容时接管或清理。用户自存的其他文件会保留。切换到 `--link` 前需先将额外文件移出目标，以免用链接替换时丢失。

复制至 Codex 标准目录时省略 Claude 专用的两个头字段。与 Claude 共用的目录、其他宿主和 `--link` 保留完整源文件。技能是否真正只读取决于宿主配置，安装脚本不授予或撤销执行权限。
