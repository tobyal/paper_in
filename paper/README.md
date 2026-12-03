# 论文管理与一键同步

本目录`E:\codex_projects\paper_in\paper`是统一模板，也是当前论文文件的主要编辑源。直接维护现有实现，不另建同步架构。

## 使用

双击 **`sync_paper.cmd`** 即可同步到GitHub **main**。结束后窗口保留成功/失败信息及提交编号，按键关闭。

三个维护脚本：

- `sync_paper.cmd`：Windows入口。
- `sync_paper.ps1`：扫描、SHA-256、增量ZIP及SSH上传。
- `sync_paper_server.py`：校验、独立稀疏worktree、精确提交及普通push。

连接参数保存在必要的`sync.config.json`中，不包含敏感信息。日常只使用上述三个脚本。

## 文件规则

- `ori/`为默认版本；当前编辑稿为[`ori/paper_main_jsjkx_revised.md`](./ori/paper_main_jsjkx_revised.md)，图片来源与正式编号见[`ori/figure_mapping.md`](./ori/figure_mapping.md)。可新增多个Markdown文件。
- 新增`AEI/`等版本时建立各自的`figures/`、`figure_mapping.md`、`submission/`，脚本自动发现，无需改配置。
- Markdown使用PNG及相对路径，例如`./figures/Fig_01.png`。
- `figures/`可保留不同格式图件，但仅同步`.png`，扩展名不区分大小写。其他文件直接跳过、不转换、不删除，仅显示跳过数量。该限制不影响其他目录的PDF、SVG等文件。
- 任意层级的`submission/`同步到服务器，但通过`/paper/**/submission/`忽略，不提交GitHub；已被Git追踪的submission会阻止同步并提示处理。
- 空目录在两端创建，不添加`.gitkeep`。图片映射表放版本根目录，不放figures。
- 本地删除/改名不会删除服务器旧文件；服务器独有文件不自动提交。已有忽略规则继续生效。

## 实际路径

- 本地：`E:\codex_projects\paper_in\paper`
- SSH别名：`ubuntuA6000`；复用现有SSH身份，使用`ClearAllForwardings=yes`，不建立新隧道。
- 服务器研究项目：`/mnt/sda/ubuntu/lkx/papers/paper_in`
- 已有Git检出：`/mnt/sda/ubuntu/lkx/papers/paper_in/publication/repository`
- main发布worktree：`/mnt/sda/ubuntu/lkx/papers/paper_in/publication/repository/.git/paper-sync-main`
- GitHub：<https://github.com/tobyal/paper_in/tree/main>

Git公共目录通过Git查询。发布worktree基于远端main、使用分离HEAD，普通推送`HEAD:refs/heads/main`，不移动原检出的分支或修改其文件和暂存区。沿用服务器Git身份与现有直连能力，不强推、不合并研究分支、不初始化本地Git。

原有`prompt.md`、`.gitignore`、ori映射表及发布worktree均已复用。旧稿`E:\0-paper_projects\paper_in`保持原样。2026-12-03已将最新版论文及其12张正式图片（含3张补充图，保留PNG/SVG/PDF）复制至`ori/`；后续主要在本目录编辑。

## 失败处理

同步失败立即停止。本地记录位于`%TEMP%\paper-sync-<id>\`；服务端状态位于上述Git公共目录的`paper-sync-state/`。

- 推送失败：提交会保留，连接恢复后重新双击，自动重试同一提交，不重复或空提交。
- 发布区有暂存修改、未提交修改、文件冲突或未知历史分歧：保留现场并停止，先人工检查；不要reset或强推。
- 符号链接、junction及越界路径会被拒绝。
- 日常仅提交本次清单中`paper/`下允许发布的文件。根目录prompt和ignore不自动提交。

首次部署才使用`sync_paper.ps1 -Initialize`追加忽略规则及发布prompt；当前项目已初始化，日常不需要此参数。旧入口与历史测试材料已移出paper，归档在项目`logs/paper_sync_cleanup_20261203/`，不参与日常同步。
