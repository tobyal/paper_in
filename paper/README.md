# 论文文件管理与同步

## 编辑位置与目录

- 本地主要编辑源：`E:\codex_projects\paper_in\paper`。本地项目是文件镜像，不要求有`.git`。
- `ori/`是初始论文版本，可按需新增多个Markdown正文；当前不创建正文。
- 新增`AEI/`等同级版本会自动同步，无需修改脚本。
- 每个版本的`figures/`仅放图片（包含PNG、SVG、PDF等），正文使用`./figures/xxx.png`等相对路径。图片来源记录写在版本根目录`figure_mapping.md`。
- 投稿材料放在任意层级的`submission/`，会同步服务器，但不会提交Git。
- 既有稿件`E:\0-paper_projects\paper_in`保持原样，本轮不自动搬入或覆盖。

## 实际服务器与GitHub

- SSH：`ubuntuA6000`，沿用本机SSH配置与密钥；所有连接设置`ClearAllForwardings=yes`，不创建隧道。
- 研究项目：`/mnt/sda/ubuntu/lkx/papers/paper_in`。
- 已有Git检出：`/mnt/sda/ubuntu/lkx/papers/paper_in/publication/repository`。研究项目根目录自身不是该仓库；不能在那里执行发布Git命令。
- Git公共目录由`git rev-parse --path-format=absolute --git-common-dir`查询，当前为上述检出的`.git`。
- main发布工作区：`/mnt/sda/ubuntu/lkx/papers/paper_in/publication/repository/.git/paper-sync-main`。
- 同步状态/推送重试记录：同一公共目录下的`paper-sync-state/`，不提交Git。
- GitHub：<https://github.com/tobyal/paper_in>，目标分支`main`。

发布工作区是已有仓库的独立稀疏worktree，仅检出`paper/`、`prompt.md`、`.gitignore`和`.gitattributes`。使用基于`origin/main`的分离HEAD，普通推送`HEAD:refs/heads/main`；原检出的分支、HEAD、文件与暂存区不随发布切换或移动。不合并研究分支，不重新建仓库，不强推。

服务器原有Git身份和SSH认证直接复用。检查时服务器Git可直连GitHub；代理端口17891未监听，同步不依赖该代理，也不额外建立隧道。

## 一键使用

双击本目录`sync.cmd`即可。窗口会显示成功/失败、main提交编号及日志位置，结束后按键关闭。

也可在PowerShell执行：

```powershell
& 'E:\codex_projects\paper_in\paper\sync.ps1'
```

首次初始化专用命令是`sync.ps1 -Initialize`，由本次安装执行。它明确允许创建根目录`prompt.md`和追加`/paper/**/submission/`规则，保留既有忽略规则。日常双击不带该参数，只提交本地清单中的`paper/`文件，不同步或提交根目录prompt、ignore、研究代码或实验结果。

同步顺序：本地清单与SHA-256 → 服务器隔离工作区检查 → 仅上传新增/变化文件 → 全清单哈希核验 → 精确暂存未被忽略的本地清单文件 → 时间戳提交 → 普通推送main。没有Git变化时不会生成空提交。继承的其他Git忽略规则仍然有效。

本地删除/改名不会删除服务器旧文件。服务器独有文件保留，不会自动加入提交。空目录会在两端创建，无需`.gitkeep`。禁止符号链接、junction和越界路径；`figures/`中的非图片会在上传前被拒绝。

## 失败与恢复

- 本地结果记录保存在`%TEMP%\paper-sync-<id>\`，包括清单、预检结果、最终结果或错误文件。失败立即停止，窗口保留原因。
- SSH或GitHub暂时不可用：恢复连接后重新双击。无需重建隧道或复制密钥。
- 推送失败但提交已生成：服务器保留提交和pending记录；下次先验证并重试该提交，不重复提交。不要reset或强推。
- 发布区有已有暂存内容、未提交的受跟踪修改、未知提交或main历史分歧：停止并保留现场，需先人工检查。脚本不会清空暂存区、自动合并或撤销改动。
- 服务端文件与上次同步记录不一致：作为冲突停止，避免覆盖服务器或GitHub上的新编辑。
- 传输损坏会在写入前被拒绝；若写入/提交阶段发生异常，保留现场，不自动回滚或清理他人内容。
- 根目录`prompt.md`及`.gitignore`的后续修改需要单独审查发布，日常脚本不会夹带。

## 实现与验证

仅依赖Windows自带PowerShell/.NET、OpenSSH，以及服务器已有Git和Python 3标准库；不下载实验数据或模型。配置在`sync.config.json`，不含密码、Token或私钥。

`tools/remote_sync.py`负责服务器校验和提交边界；`tools/test_sync.py`在临时本地bare仓库中验证增量、忽略规则、路径及失败重试，不连接正式GitHub。测试结果记录见`TESTING.md`。一键入口真实执行两次，第一次发布，第二次验证无变化不产生提交。
