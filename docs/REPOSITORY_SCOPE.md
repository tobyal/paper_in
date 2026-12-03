# 仓库精简范围（2026-12-04）

目标是保留代码、相关实验报告、复现配置和必要定量证据。当前论文维护目录`paper/`整体保留，包含两个版本的正文、正式图片、映射及同步脚本。

## 保留

- 全部234个代码/前端/脚本/补丁文件，M0运行时第三方依赖、测试、许可证和固定上游子模块。
- 当前及历史基线实验报告、OBB失败与修复记录、版本边界与数据迁移记录。
- 冻结实验配置、查询集合、评价相机、Pseudo-GT协议及质量审核汇总。
- 逐视角、逐查询、逐关系的指标表，消融/效率结果和F10—F12精确绘图数据。
- v1/v2轻量结果汇总、设备节点、实际关系边和论文关系查询trace。
- 最近维护的全部40个`paper/`文件；本次不调整论文内容或正式图片。

## 从当前Git版本移出

- 历史实验图集、重复PNG/SVG/PDF及方法图素材。
- 逐视角预测缓存、Pseudo-GT逐样本导出及独立人工审核包副本。
- 逐对象/相机的可视化导出、重复绘图备份、大型工作区哈希快照和历史运行日志。

移出均通过独立worktree中的`git rm --cached`执行，**没有删除任何服务器文件**。权威实验工作区、原发布检出及论文同步worktree均未改写；未修改算法、冻结关系、设备状态或评价数值。报告中的相关图片/文件链接转为精简前提交的永久链接，避免指向当前分支中已移出的路径。

## 历史结果与恢复

精简前提交：[`b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad`](https://github.com/tobyal/paper_in/tree/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad)。该提交保留在Git历史中，没有强推或历史重写。

- [Baseline 0 / R1图集](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/docs/GALLERY.md)
- [M1—M5图集](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/docs/industrial_world_model/GALLERY.md)
- [v1图集](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/saga_relags_v1/docs/GALLERY.md)
- [v2图集](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/saga_relags_v2/docs/GALLERY.md)
- [全部外部对比案例](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/GALLERY.md)
- [原论文实验图集](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/paper_final_experiments/docs/GALLERY.md)

在完整克隆中，可导出旧版本到独立文件，而不恢复到当前分支：

```bash
git archive --format=tar.gz --output=paper_in_before_cleanup.tar.gz b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad
```

完整研究数据仍位于`/mnt/sda/ubuntu/lkx/papers/paper_in`。本次逐文件决策、原Git对象哈希、链接更新与验证结果保存在服务器`publication/cleanup_audit_20261204/`；权威研究目录不因Git精简而成为精简版。

本次只减少当前版本的文件数量与检出体积，完整`.git`历史大小不会同步下降。需要精简下载时使用`git clone --depth 1`。

## 实际精简与校验

| 项目 | 精简前 | 精简后 |
|---|---:|---:|
| 当前版本文件数 | 3,151 | 686 |
| 文件体积合计 | 314.4 MiB | 约62.8 MiB |

从当前版本移出2,466个生成产物，新增本范围文档；检出体积减少约80%。全部234个代码/脚本/补丁文件及40个论文目录文件逐Git对象校验不变；201个Python源文件通过语法检查。配置、指标表、固定上游版本保持不变，报告正文与表格仅调整相关链接，未改变实验结论。新增断链为0，并修正历史报告副本的3处已有相对路径问题。
