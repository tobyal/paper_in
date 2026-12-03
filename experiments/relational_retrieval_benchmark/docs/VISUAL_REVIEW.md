# 实际结果目视检查与解释边界

检查了原始 RGB、相机对齐渲染，以及 Q001、Q002、Q003、Q004、Q005、Q006、Q011、Q017、Q019、Q025 的双视角对比；覆盖五种关系和八类目标。以下是对实际高亮区域的观察，不是独立人工分割真值，也不是准确率结论。全部 25 条查询保留在 [图集](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/GALLERY.md)。

## 直接观察到的案例

| 查询 | 实际输出与问题 |
|---|---|
| [Q001 冷风机在工作台左侧](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q001.jpg) | LangSplat 和 THGS 在 frame_000329 都覆盖中央冷风机，同时激活其他冷风机；THGS 还包含一小片地面。Ours 集中在中央一台。ReLaGS 该视角为空，另一视角高亮画面上缘的背景结构，触发官方回退。 |
| [Q002 蓝色箱组在分隔料架左侧](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q002.jpg) | LangSplat 高亮多个蓝色箱区域；Ours 集中到一个箱组，但其精细边界仍需人工检查。THGS 和 ReLaGS 在这两个视角只有很小区域或空掩膜。 |
| [Q003 带黑色工件夹具台在物料车左侧](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q003.jpg) | Ours 能同时显示黑色工件与夹具底座。LangSplat 还激活前景料架及其他设备；THGS 在一个视角为空，另一个视角主要选中前景料架。ReLaGS 命中的是夹具台局部，而非可见完整设备。 |
| [Q004 工作台在冷风机左侧](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q004.jpg) | LangSplat 与 THGS 的主要高亮落在参照类别冷风机上；Ours 高亮侧面的工作台。这是完整关系句可能偏向参照名词的直观例子。 |
| [Q005 多层料架在装配夹具台左侧](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q005.jpg) | Ours 在首视角包含前排多架设备；LangSplat 也覆盖较多料架但混有其他区域。THGS/ReLaGS 主要选中另一个料架，在另一视角变成前景大区域。Ours 此查询同时有不可用精细实例，不能把显示的多个料架视为完整答案。 |
| [Q006 物料车在多层料架右侧](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q006.jpg) | Ours 两视角都集中到中央物料车，LangSplat 广泛高亮多个架/车状结构，THGS 选择其他区域，ReLaGS 两视角为空。 |
| [Q011 装配夹具台在蓝色箱组前方](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q011.jpg) | LangSplat/THGS 的显著区域偏向后方箱体或架体，ReLaGS 主要覆盖冷风机，Ours 的高亮集中在白色夹具台。复杂细长构件、底部和遮挡边界仍需像素级核验。 |
| [Q017 分隔料架在冷风机后方](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q017.jpg) | LangSplat 同时高亮料架与冷风机；THGS 偏向冷风机；ReLaGS 两视角为空；Ours 返回远处的一组分隔料架结构。 |
| [Q019 蓝色箱组在工作台后方](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q019.jpg) | **Ours 的明确局限案例**：查询成功命中 obj_141f3e5dbe3a，但精细实例不可用，两个视角均为空；其粗框没有被伪装成分割。LangSplat 和 THGS 都覆盖了可见蓝色箱组，尽管存在底部遗漏或局部孔洞；ReLaGS 仅有箱体小片区域。该外部方法正例已纳入代表性展示。 |
| [Q025 物料车附近的多层料架](https://github.com/tobyal/paper_in/blob/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad/experiments/relational_retrieval_benchmark/docs/figures/queries/Q025.jpg) | 在 frame_000121，THGS、ReLaGS 和 LangSplat 都覆盖较大的前景料架；说明外部方法并非全部无效。Ours 高亮范围较窄，且存在精细实例缺失；目前不能仅凭面积断言覆盖更大或更小的一方更准确。 |

## 各方法的实际表现

**LangSplat**：能够在冷风机、蓝色箱组等外观较明确类别上形成连续、有辨识度的区域。完整关系句常同时激活多个同类物体、参照类别或其他形似设备；复杂夹具查询中也有非目标架体响应。官方逐层相对归一化/阈值会产生非空掩膜，因此 50/50 非空不能解释为检索全部正确。层次选择、三个原始响应与最终掩膜均已保存。

**THGS**：实际从 865,920 个 2DGS 高斯构建 22,317 个初始超点，随后为 9,367 / 2,433 / 1,140 个层次节点。三个语义层均为 512 维，检查无 NaN/Inf、无零特征节点。Q001、Q019 有可辨识的设备区域，Q025 可以形成较完整料架区域；但另一些查询选中错误类别或局部区域。`repeated_gaussian_sets.json` 表明，Q006/Q012/Q013/Q016/Q018/Q020/Q025 涉及五种目标类别却返回完全相同的 70,497 个高斯。这比“视角看不见”更直接地提示文本语义区分不足，但仍不能独立给出 IoU。保留官方 top-3，不根据结果加上工业规则。

**ReLaGS**：全部查询正常执行并返回非空三维集合，但 50 个固定投影中有 31 张空掩膜，14/25 查询触发官方阈值回退。若干类别在改变参照或关系后仍返回同一集合，例如三条工作台查询均返回 61 个高斯；这也可能伴随极小部件选择。Q003 有夹具局部响应，Q025 有较大料架响应；Q001 的背景高亮表明，仅有显式关系图并不能弥补类别/层次匹配错误。整场景 RGB 对齐检查排除了明显相机翻转或坐标错位；frame_000329 的 2DGS 对原图 RGB PSNR 为 24.74 dB，此数只用于渲染诊断。方向适配后的学习关系仍不保证等同于确定性工业关系。

**Ours**：在已知类别和已知空间先验条件下，所查看的冷风机、物料车、工作台、夹具与分隔料架查询通常返回更集中的设备范围，多个视角的区域身份也更稳定。这与其 M0 身份/类别/几何条件直接相关，不能全部归因于一个与外部方法等先验的算法提升。细长构件完整性、边界混入和局部重建仍是问题。4/25 查询命中至少一个精细实例不可用节点，其中 Q019 完全没有可用精细高斯。更集中的区域不等于已经证实更高 IoU。

## 展示与复核

三维独立区域采用统一虚拟相机。为避免大量黑色空白，图集每行对三个方法使用完全相同的方形像素裁剪与缩放；完整原始渲染仍在 `outputs/<method>/Qxxx/isolated_*.jpg`，裁剪参数在 `outputs/comparisons/Qxxx/display_crops.json`。这些图只展示原始三维集合，评价掩膜仍由完整场景遮挡合成生成。

本轮没有调整阈值、类别文案或查询以改善任何方法的结果。下一步应独立确认关系目标与可见像素，特别保留 Q019 等 Ours 失败案例和外部方法有效案例，再使用冻结评价接口计算投影 mIoU、Precision、Recall。

THGS 官方合并入口未显式固定 Scene 的随机视角顺序；本轮保留官方行为，并对实际生成的 `sai_nag.pt` 保存 SHA-256。离线重新构建可能产生差异，后续查询应复用本次冻结产物。
