# 工业三维世界模型：核心代码与实验报告

本仓库保留工业设备先验标注、SAGA + ReLaGS 实例/关系建模、外部对比及论文实验的代码、配置、定量结果和报告。当前论文与正式引用图片位于 [`paper/`](paper/README.md)。

2026-12-04已精简历史图集、逐视角预测、绘图素材、重复备份及运行日志。**服务器研究数据未删除，算法代码、冻结配置及指标未修改。** 完整历史结果可通过[归档说明](docs/REPOSITORY_SCOPE.md)追溯。

## 代码与阅读入口

| 内容 | 代码/运行说明 | 实验报告 |
|---|---|---|
| M0 原生3DGS工业先验标注Web | [m0](m0/README.md) | [实现说明](m0/docs/IMPLEMENTATION_REPORT.md)、[原生3DGS适配](m0/docs/NATIVE_3DGS_REPORT.md) |
| 工业世界模型 M1—M5 | [industrial_world_model](industrial_world_model/README.md) | [运行与阶段记录](industrial_world_model/README.md) |
| SAGA + ReLaGS v2，全部33台设备 | [v2代码](experiments/saga_relags_v2/README.md) | [实验报告](experiments/saga_relags_v2/EXPERIMENT_REPORT.md)、[修改记录](experiments/saga_relags_v2/MODIFICATION_REPORT.md) |
| v1训练及基础实现，v2依赖 | [v1代码](experiments/saga_relags_v1/README.md) | [实验报告](experiments/saga_relags_v1/EXPERIMENT_REPORT.md) |
| LangSplat / THGS / ReLaGS / Ours 对比 | [benchmark](experiments/relational_retrieval_benchmark/README.md) | [定量评价](experiments/relational_retrieval_benchmark/QUANTITATIVE_EVALUATION_REPORT.md)、[实验报告](experiments/relational_retrieval_benchmark/EXPERIMENT_REPORT.md) |
| 消融、效率及论文统计图 | [paper_final_experiments](experiments/paper_final_experiments/README.md) | [实验报告](experiments/paper_final_experiments/EXPERIMENT_REPORT.md)、[汇总表](experiments/paper_final_experiments/tables/) |
| ReLaGS Baseline 0 / R1 | [执行计划](EXECUTION_PLAN.md)、[scripts](scripts/) | [完整报告](EXPERIMENT_REPORT.md)、[OBB失败与修复](OBB_REPAIR_REPORT.md)、[工业问题分析](INDUSTRIAL_REVIEW.md) |
| 当前论文及同步工具 | [paper](paper/README.md) | [默认版本](paper/ori/paper_main_jsjkx_revised.md)、[CS版本](paper/cs/main.md) |

## 保留的定量证据

- 外部对比：[逐视角、逐查询、逐关系指标及总表](experiments/relational_retrieval_benchmark/evaluation/metrics/)。
- 论文实验：[外部对比指标](experiments/paper_final_experiments/E01_external_comparison/metrics/)、[消融指标](experiments/paper_final_experiments/E02_ablation/metrics/)、[机制差值](experiments/paper_final_experiments/E02_ablation/mechanism_deltas.csv)、[效率统计](experiments/paper_final_experiments/E06_computational_efficiency/)。
- 关系证据：[设备与关系记录](experiments/paper_final_experiments/E04_relation_retrieval/scene/)、[实际查询trace](experiments/paper_final_experiments/E04_relation_retrieval/queries/)。
- F10—F12：[完整精度绘图数据](experiments/paper_final_experiments/source_data/data_analysis/)。
- 原始复现：[Baseline 0及R1关键证据](evidence/)、[数据迁移](DATA_MIGRATION.md)、[逐文件来源](DATA_MIGRATION.tsv)。

外部对比和消融采用SAM-assisted Pseudo-GT，不是独立人工真值。失败、空结果、不可用实例及评价排除条件均保留在报告、冻结协议和指标中。Baseline 0的Stage 08 OBB失败及独立R1修复记录继续保留。

## 获取与复现

```bash
git clone --depth 1 --recurse-submodules https://github.com/tobyal/paper_in.git
cd paper_in
python3 scripts/bootstrap_sources.py
```

`ReLaGS/`和`external/2d-gaussian-splatting/`仍固定到原上游提交；[版本锁定](UPSTREAM.lock.json)、补丁、许可证及M0运行时依赖均保留。各实验按对应README运行；数据、模型、环境及已生成中间产物需从研究服务器准备，精简仓库不包含完整可执行实验现场。

权威工作区：`ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_in`。原视频、RGB/COLMAP、标注数据库、模型、数组、预测、掩膜及日志继续存放于该工作区；本次仅从Git当前版本移出生成产物，没有删除服务器文件，也没有重跑实验。

本次未重写Git历史；浅克隆可直接获取精简后的当前版本，完整克隆仍包含历史对象。历史图集及已移出文件见[固定归档提交](https://github.com/tobyal/paper_in/tree/b4dc3ccf778bcaa533a5cbdeebeaa049b46e53ad)。历史`PUBLICATION_MANIFEST.json`/`ARCHIVE_MANIFEST.json`描述当时的归档快照，不是当前精简目录清单。

## 来源与许可

上游代码、适配补丁、权重及第三方Web依赖遵循各自许可，见[THIRD_PARTY.md](THIRD_PARTY.md)和[licenses](licenses/)。
