# 同步机制验证

2026-12-03在服务器临时目录运行`tools/test_sync.py`，使用独立bare远程与测试研究检出，不连接正式GitHub。

已通过：

1. 基于远端main创建稀疏、分离HEAD发布worktree，初始化提交仅包含明确的论文管理文件、prompt及忽略规则。
2. 无变化时上传文件数为0，不产生空提交。
3. 修改/新增文件增量同步，自动识别AEI、中文和带空格的目录。
4. 版本根目录、更深层级及paper直属submission均能传输且不被提交。
5. 本地删除不删除服务器文件；服务器独有文件不被误提交。
6. 发布区已有无关暂存内容时停止，暂存区字节保持不变。
7. 损坏传输在写入前停止，无后续commit/push。
8. 模拟远端拒绝push，保留新提交及pending记录；恢复后重试同一提交，无重复或空提交。
9. 发布区未提交修改会停止同步；未知领先/分歧提交不自动合并或推送。
10. 服务端符号链接和路径越界被拒绝。
11. 原测试研究分支、HEAD、暂存索引、代码修改、实验修改及未跟踪文件全部保持不变，研究根目录未新增paper或prompt。

正式一键同步会显示main提交编号；每次的`manifest.json`、`prepare.json`、`result.json`或`error.txt`保存在本地`%TEMP%/paper-sync-<id>/`。服务器pending日志保存在Git公共目录的`paper-sync-state/state.json`，不纳入Git。

复查离线测试（仅依赖Git、Python 3标准库）：

```bash
python3 tools/test_sync.py
```

测试目录位于服务器`/tmp/paper-sync-tests-*`，不会将测试正文、测试submission或故障注入钩子上传正式GitHub。

## 2026-12-03 模板一致性适配：针对性验证

仅验证本次文件名与PNG过滤改动，未重复运行既有故障恢复测试。使用Windows的实际`sync_paper.ps1`连接服务器临时bare仓库：

- `.png`、`.PNG`、`.pNg`及中文/空格路径下的`.PnG`共4个文件成功同步并提交。
- figures内SVG、PDF、JPG、TIFF共4个文件正常跳过，显示数量，无报错；本地原件未修改。
- figures外的PDF正常同步；多层submission中的PDF同步服务器，但未提交。
- 试验使用临时仓库，未向正式GitHub上传测试文件。

三个正式维护脚本统一为`sync_paper.cmd`、`sync_paper.ps1`、`sync_paper_server.py`；旧入口只转发，保持单一实现。
