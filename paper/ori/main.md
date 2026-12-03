# 面向工业场景的空间关系引导三维高斯实例检索方法

**Spatial Relation-Guided 3D Gaussian Instance Retrieval for Industrial Scenes**

## 摘要

针对工业场景中同类设备语义相近、难以通过类别描述定位目标实例，以及设备粗包围框不能准确表达独立三维高斯区域的问题，提出一种工业先验引导的空间关系三维高斯实例检索方法。首先，在统一工业坐标系下依据设备粗空间范围构建显式空间关系，通过关系三元组筛选目标设备；其次，结合设备空间约束、多视角互补提示及共享尺度感知亲和特征提取设备高斯成员；最后，以设备身份关联空间关系和高斯实例，实现关系查询结果到三维区域的映射。在包含33个设备的真实工业车间中开展实验，23条有效查询在SAM辅助参考下的投影mIoU和Precision分别达到63.70%和84.33%，投影mIoU较所选外部方法的最高值提高42.83个百分点。同先验、同实例条件下，空间关系约束使投影mIoU提高17.18个百分点；精细高斯实例表达减少了参考外响应，但存在部分目标结构损失。实验结果表明，所提方法能够在已有工业设备先验条件下区分满足不同空间关系的同类设备，并返回对应三维高斯实例。

**关键词：** 工业场景；三维高斯溅射；空间关系；实例检索；工业先验

## Abstract

To address the ambiguity of same-category equipment retrieval and the limitations of coarse bounding boxes in representing individual 3D Gaussian regions, this paper proposes an industrial prior-guided method for spatial relation-based 3D Gaussian instance retrieval. First, explicit spatial relations are constructed from coarse equipment extents in a unified industrial coordinate system, and relational triplets are used to select target equipment. Second, equipment-level spatial constraints, complementary multi-view prompts, and scene-shared scale-aware affinity features are used to extract Gaussian memberships. Finally, equipment identities link spatial relations with Gaussian instances, enabling the mapping of relational query results to 3D regions. Experiments are conducted in a real industrial workshop containing 33 equipment entities. Across 23 evaluable queries with SAM-assisted reference masks, the proposed method achieves a projection mIoU of 63.70% and precision of 84.33%, exceeding the highest projection mIoU among the selected external baselines by 42.83 percentage points. With equipment priors and instance representations held fixed, spatial relation constraints improve projection mIoU by 17.18 percentage points. Refined Gaussian instances reduce responses outside reference regions but lose some target structures. The results demonstrate that, given existing equipment priors, the proposed method distinguishes same-category equipment under different spatial constraints and retrieves corresponding 3D Gaussian instances.

**Keywords:** Industrial scenes; 3D Gaussian Splatting; Spatial relations; Instance retrieval; Industrial priors

## 1 引言

工业场景世界模型通过关联设备、空间信息和语义属性，为工业环境理解及机器人任务中的对象定位提供基础[1-2]。工业车间中设备通常重复布置，仅凭类别难以确定任务所需的具体实例。例如，查询“多层料架右侧的物料车”时，不仅需要从多个物料车中定位满足空间条件的设备，还需要获取其实际三维区域。

三维高斯溅射（3D Gaussian Splatting，3DGS）[3]以显式高斯基元表达场景几何和外观。LERF[4]、LangSplat[5]实现了语言引导的三维区域查询，SAGA[6]和THGS[7]进一步支持三维实例提取。RelationField[8]和ReLaGS[9]将对象间关系引入三维场景理解，为关系引导的实例检索提供了基础。

与一般场景相比，工业车间中的设备通常具有较明确的类别和重复布局，同类设备之间的区分更多依赖其所处空间及与其他设备的关系。直接利用包含目标类别和参照对象的复合语言描述进行语义匹配，可能同时响应多个同类设备，甚至将参照对象纳入检索区域。与此同时，工业设备往往由多个局部结构构成。例如，装配夹具台包含支架、底座和夹具，多层料架具有镂空架体及内部物料。即使已知目标设备的身份和粗空间位置，仍需确定哪些高斯基元实际属于该设备。因此，确定目标设备与获得目标的三维实例是关系引导检索中相互关联但并不等价的两个问题。

部分工业车间已具有设备目录、粗空间标注及统一方向信息，可为设备粒度确定和空间关系判定提供先验。与从观测数据中重新发现对象及关系相比，利用此类信息能够直接建立设备层的空间约束，但仍需确定设备对应的高斯成员。

为解决上述问题，本文提出空间关系引导的三维高斯实例检索方法。利用已有工业设备先验分别构建设备空间关系和高斯实例，以设备身份关联二者。关系查询首先确定满足条件的设备，再返回相应高斯集合，从而将同类设备区分与三维区域提取相结合。

本文主要贡献如下：

（1）提出设备级空间关系建模与实例检索方法。在统一工业坐标系下构建显式空间关系，以关系三元组筛选同类设备，并通过设备身份映射至高斯实例。
（2）构建设备身份关联的高斯实例表达方法。结合设备粗空间约束、多视角互补提示及共享亲和特征提取高斯成员，使空间关系的组织与实例可用性分离。

## 2 相关工作

### 2.1 三维场景语义表达与实例提取

神经辐射场（Neural Radiance Fields，NeRF）[10]及3DGS为多视角场景建模提供了基础。LERF通过语言特征实现开放词汇查询，OpenNeRF[11]将像素级视觉语义特征关联至三维辐射场，LangSplat利用语言特征压缩及高斯特征渲染定位三维语义区域。但语义相关区域不一定对应具有独立身份的对象。

Gaussian Grouping[12]利用Segment Anything Model（SAM）[13]掩膜监督高斯身份编码；SAGA利用尺度感知对比学习构建亲和特征场，并根据提示提取高斯成员；THGS通过超点图组织多粒度高斯区域。上述方法支持三维实例提取。本文复用SAGA的亲和学习机制，利用已有设备身份、粗空间范围及多视角提示限定实例粒度，并采用CLIP[14]辅助类别描述匹配。

### 2.2 三维空间关系建模与实例检索

场景图以对象节点和关系边表达场景语义。文献[15]引入对象属性辅助图像场景图中的关系识别；ConceptGraphs[16]将开放词汇语义特征关联至三维对象，支持场景理解和任务查询。RelationField利用连续特征场表达对象关系，ReLaGS则结合层次化高斯实例、语义特征及关系预测构建显式场景图，实现三元组引导的三维实例定位。

本文与上述工作具有共同的关系引导实例检索目标，但所利用的信息条件有所不同。在已有设备身份、类别及粗空间位置的工业场景中，左右、前后及邻近等空间关系可以依据统一坐标系中的设备范围直接判定。本文利用这一特点，将显式关系建立在设备身份层，并与高斯成员层关联，从而将研究重点由对象及关系的重新发现转向既有工业空间信息约束下的目标实例检索。此处的空间关系限于具有明确几何定义的关系，不涉及一般功能关系、交互关系或开放词汇关系预测。

## 3 空间关系引导的三维高斯实例检索方法

### 3.1 问题定义与总体框架

设已重建的三维高斯场景为 $\mathcal G=\{g_j\}_{j=1}^{N}$，其中 $g_j=(\boldsymbol\mu_j,\boldsymbol\Sigma_j,\alpha_j,\mathbf h_j)$ 分别包含高斯中心、协方差、透明度和外观属性。场景具有配准的图像及相机参数 $\mathcal V=\{(I_v,K_v,T_v)\}$。已知工业设备先验及关系查询定义为

$$
\mathcal P=\{(id_i,c_i,B_i)\}_{i=1}^{n},\qquad q=\langle s,p,o\rangle, \tag{1}
$$

其中，$id_i$ 为设备身份，$c_i$ 为设备类别，$B_i$ 为统一工业坐标系下的有向包围框（Oriented Bounding Box，OBB）；$s$、$p$ 和 $o$ 分别表示目标描述、空间关系和参照描述。设备先验为已有人工粗标注，并非精细三维实例真值。本文在不改变原始高斯场景的条件下，确定满足关系查询的设备集合 $\mathcal I(q)$，并返回其对应的可用高斯集合 $\widehat{\mathcal G}_q$。

总体框架如图1所示。离线阶段，关系分支根据粗空间属性构建设备关系，实例分支通过空间约束和亲和特征提取设备高斯成员；两分支通过设备身份关联。在线阶段，根据查询三元组匹配设备并筛选目标，再通过身份索引返回高斯成员，无需重复执行实例提取。

![图1 工业先验引导的空间关系三维实例检索框架](./figures/Fig01_Overall_Framework.png)

**图1 工业先验引导的空间关系三维实例检索框架。** O09为实例提取示例，特征向量为示意；Q006返回O07，图中仅示出部分匹配关系。*表示局部可用实例，†表示精细实例不可用的展示代理。

**Fig. 1 Framework of industrial prior-guided spatial relation-based 3D instance retrieval.** O09 illustrates actual instance extraction with schematic feature vectors. Q006 returns O07, with selected matched relations shown. An asterisk denotes partial availability; a dagger denotes a display proxy for an unavailable fine instance.

### 3.2 设备级空间关系建模与目标定位

#### 3.2.1 统一工业坐标下的空间关系表达

将统一工业坐标系的 $+X$、$+Y$ 和 $+Z$ 分别定义为右、前和上。设备OBB角点在各轴上的最小值和最大值分别记为 $\mathbf l_i$ 和 $\mathbf u_i$。

与直接比较设备中心位置不同，本文根据设备空间范围的轴向间隔判定方向关系。对于不同设备 $i,j$，定义

$$
\begin{aligned}
(i,\mathrm{left\_of},j)&\iff u_i^x<l_j^x-\varepsilon,\\
(i,\mathrm{right\_of},j)&\iff l_i^x>u_j^x+\varepsilon,\\
(i,\mathrm{in\_front\_of},j)&\iff l_i^y>u_j^y+\varepsilon,\\
(i,\mathrm{behind},j)&\iff u_i^y<l_j^y-\varepsilon.
\end{aligned} \tag{2}
$$

其中，$\varepsilon$ 为方向间隔阈值。该定义要求设备在相应方向上具有明确的空间范围间隔，左右、前后关系分别互为逆关系，且不随观察视角变化。

为考虑设备尺度和空间范围对邻近关系的影响，采用轴对齐范围之间的三维间隔定义邻近关系：

$$
d_{ij}=\left\|\max(\mathbf l_j-\mathbf u_i,\mathbf l_i-\mathbf u_j,\mathbf 0)\right\|_2,\qquad
(i,\mathrm{near},j)\iff d_{ij}<\delta. \tag{3}
$$

式中，最大值按分量计算，$\delta$ 为邻近阈值，范围重叠时 $d_{ij}=0$。本文取 $\varepsilon=0.02$、$\delta=0.35$，均为未标定的SfM相对尺度单位。此外，根据OBB中心距离确定指定目标类别内的最近设备（并列容差为 $10^{-6}$），作为扩展关系。

据此构建设备关系图 $\mathcal H=(\mathcal E,\mathcal R)$，$\mathcal E$ 为全部设备节点，$\mathcal R$ 为满足规则的有向三元组集合。同一设备对可具有多种关系，邻近关系具有对称性。

#### 3.2.2 关系约束下的设备身份筛选

设 $\mathcal M(\cdot)$ 为设备目录匹配函数。对于已知设备名称、类别和别名，直接返回对应的设备集合。对于受支持的英文类别描述，利用CLIP[14]文本特征与类别文本、视觉原型的加权相似度辅助匹配，并根据预设条件确定类别或拒识。文本原型由类别名称、英文别名及外观描述的归一化特征聚合得到，视觉原型由训练图像中的代表性设备框裁剪特征聚合得到。同类别设备共享语义原型，但具有独立的设备身份和空间属性。

对于关系查询 $q=\langle s,p,o\rangle$，分别得到目标候选 $C_s$ 与参照候选 $C_o$，并按照查询关系筛选目标身份：

$$
\begin{aligned}
C_s&=\mathcal M(s),\qquad C_o=\mathcal M(o),\\
\mathcal I(q)&=\{i\in C_s\mid\exists j\in C_o,\ (i,p,j)\in\mathcal R\}.
\end{aligned} \tag{4}
$$

式(4)采用存在性约束，即目标候选只需与至少一个符合参照描述的设备满足指定关系，即可被保留。当查询具有多个满足条件的设备时，返回全部匹配身份，而非强制确定唯一目标。因此，即使目标类别保持不变，也可以通过改变关系或参照描述获得不同的设备集合。本文主要评价查询均使用目录中的已知类别描述，CLIP辅助匹配不作为开放词汇能力的验证。

### 3.3 工业先验约束的高斯实例表达

关系筛选得到的是设备身份集合，尚不能直接给出目标的实际三维区域。为此，本文在各设备粗空间范围内利用共享亲和特征确定对应的高斯成员。

#### 3.3.1 设备候选约束与多视角互补提示

设 $T_{\mathrm{ind}}$ 为原始场景坐标至统一工业坐标的变换，$B_{\mathrm{scene}}$ 为工业场景范围。利用高斯中心与设备粗空间范围的包含关系，构建设备 $i$ 的高斯候选集合：

$$
\mathcal C_i=\{g_j\in\mathcal G\mid T_{\mathrm{ind}}(\boldsymbol\mu_j)\in B_i\cap B_{\mathrm{scene}}\}. \tag{5}
$$

粗空间范围确定设备级搜索粒度，但不直接作为最终实例。考虑到工业设备可能包含多个具有不同外观和可见性的局部结构，本文从已有训练观测及完整场景虚拟渲染中选择具有互补性的参考视角。设 $A_{iv}$ 为设备候选在视角 $v$ 中可见贡献超过指定阈值的像素数，$u_{iv}$ 为该视角相对于已选视角新增的可见候选高斯比例，$d_v$ 为该视角与已选视角之间的最小方向夹角除以 $\pi$，则参考视角的贪心选择评分为

$$
J_i(v)=\gamma_v\left[0.50\sqrt{\frac{A_{iv}}{A_{\max}}}+0.35\min(3u_{iv},1)+0.15\min(3d_v,1)\right]. \tag{6}
$$

其中，$A_{\max}$ 为当前候选视角的最大有效像素数，首次选择时令 $d_v=1$，真实和虚拟参考观测的权重 $\gamma_v$ 分别为1.12和1。该评分综合考虑候选区域可见性、新增三维覆盖及观察方向差异。每个设备最多选择3个真实参考视角和2个虚拟参考视角。

在选定视角中，将设备OBB投影至图像形成框提示，利用SAM生成候选掩膜，并根据掩膜预测质量、框外比例以及与候选高斯可见贡献的一致性进行筛选。在有效掩膜与高贡献区域的交集中，采用距离变换选择内部像素，并在图像子区域内选取空间分散的正提示点，形成设备相关的多视角提示集合 $\mathcal T_i$。对少数困难设备允许有记录的离线视觉检查和有限提示修正。多视角提示用于提供不同局部结构的外观信息，设备空间范围则限制这些提示所对应的三维搜索区域。

#### 3.3.2 场景共享亲和特征与设备成员关联

采用SAGA[6]的尺度感知亲和特征学习机制，在固定原始高斯几何和外观的基础上，为各高斯基元附加32维亲和特征 $\mathbf f_j$。利用多视角SAM掩膜及其深度反投影区域尺度进行对比学习，并沿用SAGA的近邻平滑与尺度门控训练方式。其中，训练区域尺度由反投影点集 $\mathcal X$ 的空间分布计算为 $2\|\operatorname{Std}(\mathcal X)\|_2$。亲和特征在同一场景中只训练一次，各设备共享该特征场，并依据自身空间尺度及提示进行实例提取。

设设备OBB的三轴尺寸为 $\mathbf b_i$，采用其对角线长度除以 $\sqrt{3}$ 近似设备尺度。利用训练区域尺度分布的分位数映射 $Q$ 和冻结尺度门控函数 $h$ 获得对应的特征通道权重 $\mathbf w_i$。从各参考视角的亲和特征渲染图中读取提示点特征 $\mathbf t_{ik}$，并在设备候选内计算多提示最大亲和度：

$$
\begin{aligned}
\mathbf w_i&=h\left(Q\left(\frac{\|\mathbf b_i\|_2}{\sqrt 3}\right)\right),\\
S_i(g_j)&=\max_{k\in\mathcal T_i}\frac{1+\cos(\mathbf w_i\odot\mathbf f_j,\mathbf w_i\odot\mathbf t_{ik})}{2},\\
\mathcal G_i^{\mathrm{pre}}&=\{g_j\in\mathcal C_i\mid S_i(g_j)>\tau_a\}.
\end{aligned} \tag{7}
$$

其中，$\odot$ 表示逐通道乘法，$\tau_a$ 为亲和度阈值，本文取0.85。通过对多个提示取最大亲和度，与任一有效局部提示相匹配的候选高斯均具有被保留的机会，以适应设备由多个局部结构组成的特点。若同一高斯被多个设备选中，则依据已存储亲和度的最大值分配唯一设备身份，分数相同时采用固定设备顺序。该处理用于消除成员重复，不将不同设备尺度门控下的亲和度视为统一校准的归属概率。

经候选约束、亲和筛选及冲突分配后，建立设备实体表达：

$$
E_i=(id_i,c_i,B_i,\mathcal G_i,a_i),\qquad a_i\in\{0,1\}. \tag{8}
$$

其中，$\mathcal G_i$ 为设备最终高斯成员集合，$a_i$ 为离线视觉质量检查记录的精细实例可用标记。对于能够表达目标身份的可用或局部可用实例，令 $a_i=1$；对于存在明显结构混杂或暂不适于精细输出的实例，令 $a_i=0$。后一种情况下仍保留设备身份、类别及粗空间属性。由此，设备实体同时具备关系定位所需的空间信息以及实例检索所需的高斯成员索引。

### 3.4 空间关系与高斯实例的解耦关联

精细高斯成员受遮挡、重建缺失和亲和筛选影响，其范围不一定能准确表达设备实际占据空间。为此，将关系构建过程记为 $\mathcal R=\Phi(\{B_i\}_{i=1}^{n})$，其中 $\Phi$ 为固定工业坐标系下的几何规则。通过设备身份关联关系与高斯成员，在先验和规则不变时，实例成员或可用性的变化不改变关系集合，如图2所示。

![图2 设备空间关系与高斯实例的解耦关联机制](./figures/Fig02_Decoupled_Relation_Instance_Mechanism.png)

**图2 设备空间关系与高斯实例的解耦关联机制。** Available及Partial对应 $a_i=1$，Unavailable对应 $a_i=0$；B指向A的边为右侧关系，无向边为邻近关系。图中布局和实例状态为机制示意，并非处理前后对比或鲁棒性实验。

**Fig. 2 Identity-linked decoupling of spatial relations and Gaussian instances.** Available and Partial correspond to $a_i=1$; Unavailable corresponds to $a_i=0$. The B-to-A edge denotes right-of; the undirected edge denotes near. Layout and availability states are schematic, not a before/after comparison or robustness test.

在式(4)确定目标身份后，通过式(8)中的设备成员索引实现关系查询到三维高斯实例的映射：

$$
\widehat{\mathcal G}_q=\bigcup_{i\in\mathcal I(q),\ a_i=1}\mathcal G_i,\qquad
\mathcal U(q)=\{i\in\mathcal I(q)\mid a_i=0\}. \tag{9}
$$

其中，$\widehat{\mathcal G}_q$ 为可返回的实际三维高斯集合，$\mathcal U(q)$ 为满足空间关系但精细实例不可用的设备身份集合。对于此类设备，系统保留其关系匹配身份及粗空间位置，不使用其他设备实例替代。因而，关系检索的结果不仅能够描述满足条件的设备，也能够明确其实际三维区域是否可用。

在线查询只需进行目录匹配、关系筛选和索引访问；同一查询结果可直接用于不同视角的渲染。

## 4 实验与结果分析

### 4.1 实验设置

**（1）工业场景及设备先验。** 实验采用包含装配、物料存储及生产辅助设施的真实工业车间。已有三维高斯场景包含1 828 777个原生高斯基元及350张配准RGB图像，其中306张为训练观测，44张为检索评价的留出观测。该划分用于本文亲和特征构建、提示选择及检索评价，原始高斯场景已预先完成重建。已有人工粗标注（M0 r29）提供33个设备的身份、类别和OBB，以及统一工业坐标系。其中包括物料车6个、装配夹具台3个、带黑色工件的夹具台5个、多层料架9个、蓝色箱组3个、立式移动冷风机3个、工作台2个及分隔式料架2个。图3展示原始工业场景及对应的设备空间先验。该先验为本文方法的已知输入，而非独立精细实例真值。

![图3 工业场景及设备空间先验](./figures/Fig03_Industrial_Scene_and_Priors.png)

**图3 工业场景及设备空间先验。** (a) 真实工业场景RGB图像；(b) 同一相机下的原始三维高斯场景及33个设备的粗包围框，边框颜色对应设备身份。

**Fig. 3 Industrial scene and equipment spatial priors.** (a) A real industrial RGB observation; (b) the native Gaussian scene with coarse boxes for 33 equipment identities under the same camera. Box colors encode equipment identities.

**（2）对比方法与关系查询。** 参考ReLaGS[9]的关系引导主体实例分割任务，选取LangSplat[5]、THGS[7]及ReLaGS[9]作为外部对比方法。LangSplat采用已有语言高斯模型及原有语义响应流程；THGS在已有二维高斯溅射（2D Gaussian Splatting，2DGS）[17]场景及训练图像语义特征上构建层次化表示；ReLaGS沿用其层次实例、语义及关系预测机制，并对关系几何输入进行全局工业方向对齐。LangSplat与THGS接收完整英文关系描述，ReLaGS及本文方法接收对应关系三元组。外部方法保持各自原有查询规则，不使用本文的设备级身份、类别及粗框先验；ReLaGS仅共享全局方向标定。因此，外部对比用于考察已有工业先验条件下本文方法与现有方法直接应用的表现差异，而具体机制的作用通过相同先验下的内部对照进行分析。

依据设备实际布局构建左侧、右侧、前方、后方和邻近5类关系查询，每类5条，共25条，覆盖8个目标类别。查询不使用人工设备编号，优先选取具有同类设备区分需求的对象组合。评价目标按照式(4)的存在性条件确定，允许返回多个目标。对每条查询在预测前固定2个留出视角，共50个查询—视角组合，涉及29个不同相机。所有方法使用相同相机和938×528的评价分辨率。

**（3）投影评价与参考掩膜。** ReLaGS原论文在ScanNet++[18]上通过高斯与点云对应关系进行点级三维mIoU评价。由于本工业场景缺少独立的精细三维实例真值，且外部方法的基础高斯表示存在差异，本文在固定真实视角下评价检索区域的可见投影一致性。对于输出高斯集合的方法，采用完整场景的原生渲染器计算目标成员的像素贡献，并进行二值化：

$$
W_{qv}(\mathbf u)=\sum_{g_j\in\widehat{\mathcal G}_q}a_{jv}(\mathbf u)\prod_{k<j}(1-a_{kv}(\mathbf u)),\qquad
P_{qv}(\mathbf u)=\mathbf 1[W_{qv}(\mathbf u)>0.5]. \tag{10}
$$

其中，$a_{jv}(\mathbf u)$ 为高斯在视角 $v$ 的像素 $\mathbf u$ 处的有效投影透明度，乘积项考虑完整场景中深度排序在前的全部高斯基元的遮挡。LangSplat使用其原有语义响应及掩膜生成流程。独立实例的无背景渲染仅用于三维结构展示，不参与投影精度计算。

评价参考在留出RGB图像中通过SAM辅助分割获得。依据M0设备身份及本文空间关系定义，在不使用各方法预测的条件下确定查询目标集合，通过投影框及必要的正负点提示生成设备可见掩膜，并对明显存在相邻设备混入或目标区域缺失的结果进行离线视觉检查和有限修订。多目标查询使用各目标掩膜的并集。最终23条查询、44个查询—视角组合进入定量评价，Q005、Q025的全部视角及Q009、Q010各一个视角因参考不可靠而排除。各方法共享相同有效样本，参考有效而预测为空的样本计零。该参考为SAM辅助参考（Pseudo-GT），未经独立人工精细标注确认，其目标身份与本文方法共享M0先验和关系定义。

设 $R_{qv}$ 为参考掩膜，$P_{qv}$ 为预测掩膜，交并比（IoU）、查准率（Precision）及查全率（Recall）定义为

$$
\mathrm{IoU}_{qv}=\frac{|P_{qv}\cap R_{qv}|}{|P_{qv}\cup R_{qv}|},\qquad
\mathrm{Precision}_{qv}=\frac{|P_{qv}\cap R_{qv}|}{|P_{qv}|},\qquad
\mathrm{Recall}_{qv}=\frac{|P_{qv}\cap R_{qv}|}{|R_{qv}|}. \tag{11}
$$

空预测的三个指标均记为0。对任意指标 $M$，首先在查询内部平均有效视角，再对全部有效查询等权平均：

$$
\overline M=\frac{1}{|\mathcal Q_e|}\sum_{q\in\mathcal Q_e}\frac{1}{|\mathcal V_e(q)|}\sum_{v\in\mathcal V_e(q)}M_{qv}. \tag{12}
$$

其中，$\mathcal Q_e$ 为有效查询集合，$\mathcal V_e(q)$ 为查询 $q$ 的有效视角集合。主要指标为投影mIoU，同时报告平均Precision及Recall；这些指标不等同于点级三维分割精度。

**（4）实现细节。** 实验使用NVIDIA RTX A6000 GPU。共享亲和特征采用SAGA官方训练机制，特征维度为32，近邻数为16，学习率为0.0025，训练10 000次迭代，使用57个真实训练观测和17个已有虚拟训练观测。所有设备提取均复用同一亲和特征检查点。新参考视角宽度为960像素，SAM采用ViT-H模型，每个有效视角通常最多选择7个正提示点。候选贡献的可见像素阈值为0.65，提示点选自贡献超过0.75的区域；默认掩膜筛选要求SAM预测质量不低于0.72、框外比例不超过0.15，并考虑与粗候选贡献的一致性。少数困难设备采用已记录的参考筛选放宽或视觉提示修正，最终亲和度阈值统一为0.85。辅助类别匹配采用CLIP ViT-B/16的512维文本与视觉原型，两者权重分别为0.8和0.2。44个留出视角不参与亲和学习、提示和参数选择。全部33个设备均进行实例提取，依据离线视觉检查记录，20个实例可用，10个局部实例可用，3个精细实例暂不可用。

### 4.2 工业空间关系表达与整体检索性能

#### 4.2.1 设备级三维空间关系表达

图4展示工业场景中设备实体及其显式空间关系。设备关系图包含全部33个设备节点与2020条有向关系记录，其中左、右、前、后和邻近关系共1756条，扩展最近关系264条。30个可用或局部可用实例共包含613 549个原有高斯成员；其余3个设备O06、O11和O28保留身份、类别及空间属性。为展示全部设备的空间布局，图中使用已有粗候选或诊断高斯代理辅助显示这3个设备，但不将代理计入可用精细实例集合。

![图4 工业三维空间关系图及代表性设备关系邻域](./figures/Fig04_Industrial_Relation_Graph_Enhanced.png)

**图4 工业三维空间关系图及代表性设备关系邻域。** 左侧保留真实设备布局并展示9条代表性空间关系；右侧分别展示O07物料车和O11蓝色箱组的代表性一跳关系邻域，包含5个和4个邻居。蓝色、橙色及青绿色分别表示左右、前后及邻近关系；方向箭头由主体指向参照客体，邻近关系以无向边表示。局部图布局不对应实际几何位置。*表示实例局部可用，†和虚线节点表示精细实例不可用，左侧相应代理仅用于展示。

**Fig. 4 Industrial 3D spatial relation graph and representative equipment relation neighborhoods.** The left view preserves the true equipment layout and shows nine representative relations. The right view illustrates one-hop neighborhoods of material cart O07 and blue bin group O11, containing five and four neighbors, respectively. Blue, orange, and teal denote left/right, front/behind, and near relations. Directional arrows point from subjects to reference objects; near links are undirected. Neighborhood layouts are abstract rather than metric. Asterisks denote partial availability; daggers and dashed nodes indicate unavailable fine instances, whose proxies on the left are for visualization only.

O07具有可返回实例，而O11虽无可用精细实例，仍参与关系匹配，可作为目标或参照设备，体现了关系与实例可用性分离的特点。关系记录数量不作为独立关系预测准确率。

图5以Q006“多层料架右侧的物料车”为例，展示由类别候选到目标设备O07的关系筛选过程，其定量结果见4.3节。

![图5 空间关系约束下的同类设备筛选](./figures/Fig05_Relation_Constrained_Selection.png)

**图5 空间关系约束下的同类设备筛选。** (a) 仅类别匹配；(b) 工业X/Y坐标下的候选与匹配关系，6个目标筛至O07，9个参照中6个满足关系；(c) 关系约束后结果。插图为轴向间隔 $l_{O07}^{x}-u_{O08}^{x}=0.697>0.02$，(a)(c)使用同一完整视角。

**Fig. 5 Same-category equipment selection under spatial relation constraints.** (a) Category-only retrieval; (b) selection in industrial X/Y coordinates, reducing six targets to O07 with six of nine anchors satisfying the relation; (c) relation-constrained retrieval. The inset shows axial extent separation of 0.697 > 0.02. Panels (a,c) use the same full view.

#### 4.2.2 外部方法对比

表1给出整体对比结果。本文方法的投影mIoU、Precision及Recall分别为63.70%、84.33%及70.21%，其中mIoU较外部方法中的最高值提高42.83个百分点。

**表1 关系引导工业设备实例检索整体对比**

**Table 1 Overall comparison of relation-guided industrial equipment instance retrieval**

| 方法 | 设备粗先验 | 投影mIoU/% ↑ | Precision/% ↑ | Recall/% ↑ |
|:--|:--:|--:|--:|--:|
| LangSplat | 否 | 20.87 | 29.28 | 36.32 |
| THGS | 否 | 8.68 | 14.40 | 10.16 |
| ReLaGS | 否 | 0.35 | 11.00 | 0.35 |
| Ours | 是 | **63.70** | **84.33** | **70.21** |

注：23条有效查询、44个查询—视角组合，采用SAM辅助参考；外部方法无设备级先验，基础3DGS/2DGS表示存在差异。

LangSplat和THGS在复合关系描述下可能同时响应其他同类设备及参照对象。ReLaGS在当前场景中的投影mIoU为0.35%，44个有效评价组合中30个为空预测；经坐标对齐、层次索引及投影一致性复核，未发现明确工程错配。该结果仅反映现有方法在本场景中的直接应用表现，不能将整体差异归因于单一算法模块。

图6进一步比较4条具有代表性的关系查询。在Q001“工作台左侧的冷风机”中，LangSplat和THGS均能够响应目标设备，本文进一步获得较集中的目标区域，查询平均IoU达到96.39%。对于Q003“物料车左侧的带黑色工件夹具台”，LangSplat同时响应部分料架、箱体及夹具，本文通过关系条件确定目标夹具台，展示视角IoU由13.1%提高至62.4%。在Q024“工作台附近的物料车”中，本文返回两个满足邻近条件的设备。相反，在Q019“工作台后方的蓝色箱组”中，匹配设备O11的精细实例不可用，本文未返回有效高斯区域，查询平均IoU为0；LangSplat和THGS在该查询中分别达到63.08%和55.66%。该失败案例说明，空间关系确定匹配身份并不意味着能够获得有效的精细三维区域，最终检索仍受到实例表达质量的约束。

![图6 空间关系引导实例检索定性对比](./figures/Fig06_Relation_Guided_Qualitative_Comparison.png)

**图6 空间关系引导实例检索定性对比。** 四行依次为Q001、Q003、Q024、Q019。绿色为参考，红色为预测，青色框为匹配参照；O11†虚线框为粗位置，精细预测为空。IoU为完整展示视角数值。

**Fig. 6 Qualitative comparison of spatial relation-guided instance retrieval.** Rows show Q001, Q003, Q024, and Q019. Green denotes references, red predictions, and cyan boxes matched anchors. The dashed O11† box marks only its coarse location; its fine prediction is empty. IoUs are full-view values.

由表2可知，本文在5类关系组中均取得最高的平均投影IoU，前方和邻近分别达到70.57%和69.94%。后方关系表现相对较低（49.14%），与该组包含不可用精细实例等困难查询有关。

**表2 不同空间关系的检索性能**

**Table 2 Retrieval performance across spatial relation types**

| 空间关系 | 有效查询数 | 有效查询—视角数 | LangSplat/% | THGS/% | ReLaGS/% | Ours/% |
|:--|--:|--:|--:|--:|--:|--:|
| 左侧 | 4 | 8 | 24.35 | 20.32 | 0.36 | **65.91** |
| 右侧 | 5 | 8 | 19.61 | 12.54 | 0.08 | **64.61** |
| 前方 | 5 | 10 | 18.37 | 0.00 | 0.00 | **70.57** |
| 后方 | 5 | 10 | 23.22 | 11.13 | 1.23 | **49.14** |
| 邻近 | 4 | 8 | 19.14 | 0.00 | 0.00 | **69.94** |

注：数值为各关系组内有效查询等权平均的投影IoU，评价参考与表1相同。

补充图S1中，本文逐查询IoU中位数为66.25%，四分位数为54.14%及77.96%；19条查询的IoU不低于50%，而LangSplat、THGS及ReLaGS分别为5、2和0条。本文在21条查询上严格优于全部外部方法，低分查询亦保留在统计中。

### 4.3 消融实验与空间关系筛选分析

为分析各机制的作用，在相同先验及评价条件下设置两种消融配置：w/o Relation保留精细实例，取消式(4)的关系筛选；Box-based保留关系匹配及可用性条件，以式(5)的粗候选替换精细成员。另外，设置全部33个设备粗候选均可返回的补充配置。结果见表3。

**表3 精细实例表达与空间关系约束的机制对照**

**Table 3 Comparison of refined instance representation and spatial relation constraints**

| 配置 | 精细实例 | 关系约束 | 可用性条件 | 投影mIoU/% ↑ | Precision/% ↑ | Recall/% ↑ |
|:--|:--:|:--:|:--|--:|--:|--:|
| w/o Relation | ✓ | — | 精细实例可用性 | 46.52 | 59.18 | 70.54 |
| Box-based | — | ✓ | 同Ours | 62.95 | 70.33 | **83.72** |
| Ours | ✓ | ✓ | 精细实例可用性 | **63.70** | **84.33** | 70.21 |
| 补充：Box-based (all 33) | — | ✓ | 全部粗框 | 68.07 | 72.51 | 90.94 |

注：Box-based与Ours的匹配、返回身份相同，仅成员不同；all 33同时放宽可用性。粗体为前三项最佳值。

在设备先验、精细高斯成员及类别匹配相同的情况下，引入空间关系约束使投影mIoU由46.52%提高至63.70%，Precision由59.18%提高至84.33%，而Recall仅下降0.33个百分点。图7(a)展示23条查询的逐查询IoU差值，其中20条取得改善、2条保持不变、1条下降，Q006、Q007和Q024分别提高53.07、50.04和45.65个百分点。相比之下，图7(b)所示精细实例表达的平均IoU增益为0.75个百分点，其具体原因将在第4.4节分析。

![图7 空间关系与精细实例的机制贡献](./figures/Fig07_Relation_and_Entity_Mechanism_Contribution.png)

**图7 空间关系与精细实例的机制贡献。** (a) Ours相对w/o Relation的逐查询IoU差值；(b) Ours相对同可用性Box-based的逐查询IoU差值。两图使用相同23条查询、关系分组和纵轴范围，虚线表示平均差值；正、负及零变化分别以蓝色、橙色和空心圆表示。

**Fig. 7 Contributions of spatial relation constraints and fine-instance representation.** (a) Query-wise IoU differences between Ours and w/o Relation; (b) differences between Ours and availability-matched Box-based. Both panels share the same 23 queries, relation groups, and vertical range. Dashed lines indicate mean differences; blue, orange, and open circles indicate positive, negative, and zero changes.

为解释空间关系约束所带来的变化，进一步统计参考外响应（FP）及参考区域漏选（FN）。以各视角的参考掩膜面积为分母，沿用式(12)的平均方式，引入关系约束后平均 $\mathrm{FP}/|R|$ 由70.67%降至10.23%，而平均 $\mathrm{FN}/|R|$ 仅由29.46%变为29.79%。这表明该机制主要减少非目标设备的区域响应，而非通过改变高斯实例成员提高目标覆盖率。此处 $\mathrm{FP}/|R|$ 为相对于参考区域面积的额外响应量，并非以背景面积为分母的假正率。

图5的Q006中，6个物料车候选仅O07满足关系，且9个料架中有6个与其满足右侧关系。在frame_000321中，筛选前后与参考交集均为29 471像素、漏选均为719像素，参考外响应由38 965降至505像素，IoU由42.6%提高至96.0%。

除减少不满足条件的同类候选外，关系条件还能够在相同类别中确定不同目标。表4比较目标类别均为物料车的Q006、Q013和Q024。三条查询均具有O07、O27、O29、O30、O32和O33共6个初始目标候选，但随着关系及参照对象变化，分别返回O07、O27，以及O30和O32。对应查询平均IoU为96.27%、92.28%和76.00%。

**表4 同类设备在不同关系条件下的目标集合**

**Table 4 Target sets for the same equipment category under different relational conditions**

| Query | 目标类别 | 关系及参照 | 返回目标 | 平均IoU/% |
|:--|:--|:--|:--|--:|
| Q006 | 物料车 | 多层料架右侧 | O07 | 96.27 |
| Q013 | 物料车 | 分隔式料架前方 | O27 | 92.28 |
| Q024 | 物料车 | 工作台附近 | O30、O32 | 76.00 |

为进一步说明目标集合变化的空间依据，根据式(2)和式(3)计算各候选相对于关系判定边界的几何余量。右侧、前方和邻近关系分别采用 $\max_{j\in C_o}(l_i^x-u_j^x-\varepsilon)$、$\max_{j\in C_o}(l_i^y-u_j^y-\varepsilon)$ 和 $\max_{j\in C_o}(\delta-d_{ij})$。正余量表示至少存在一个满足关系的参照设备，其余候选不满足查询。补充图S2展示三条查询的全部6个候选余量，正余量集合与实际返回身份一致。该余量仅用于解释既定规则的筛选过程，不作为新增关系评分或独立精度指标。

25条查询累计匹配108次类别候选，关系筛选后保留39次匹配，其中17条查询匹配唯一目标、8条匹配多个目标；35次匹配具有可用精细实例，其余4次涉及2台设备。候选规模反映筛选作用，不作为独立关系准确率。

### 4.4 高斯实例表达对检索区域的影响

在相同设备匹配及可用性条件下，精细成员相较Box-based使Precision提高14.00个百分点，Recall下降13.51个百分点，投影mIoU提高0.75个百分点（表3）。图7(b)中12条查询IoU提高、10条下降、1条不变。平均 $\mathrm{FP}/|R|$ 由34.95%降至10.23%，$\mathrm{FN}/|R|$ 由16.28%升至29.79%，表明精细成员筛选在减少非目标响应的同时可能遗漏目标结构。

补充图S3以多层料架O09为例，展示从粗候选到精细成员的实际提取过程。该设备使用2个真实训练参考视角及14个有效提示点。99 089个粗候选高斯经亲和阈值筛选后保留77 804个，再经冲突分配得到71 325个最终成员。提取结果保留了较多架体结构并减少部分周围模糊基元，但未保留的集合中仍存在部分杆件。该例说明亲和特征能够在粗框内部进一步选择成员，同时其筛选结果并不等同于完整的目标真值。

图8比较两种典型变化。对于Q007“蓝色箱组右侧的多层料架”，粗候选包含相邻箱体等非目标区域，精细提取将展示视角的参考外响应由13 188个像素降至337个，参考漏选由963个增加至2 072个，IoU由38.6%提高至76.3%。对于Q011“蓝色箱组前方的装配夹具台”，精细提取虽然减少了部分非目标响应，却未充分保留上部夹具等结构，参考漏选由1 875个像素增至11 857个，IoU由71.7%下降至48.4%。两个结果表明，精细实例表达的最终收益与粗框污染程度、目标结构复杂性及局部亲和特征有关。

![图8 设备级高斯实例表达对关系检索区域的影响](./figures/Fig08_Entity_Representation_Effect_on_Retrieval.png)

**图8 设备级高斯实例表达对关系检索区域的影响。** 在相同匹配身份、空间关系及可用性条件下比较同可用性粗候选与精细实例。上行为Q007（frame_000185），下行为Q011（frame_000177）；依次展示SAM辅助参考、粗候选及精细实例，绿色、橙色、紫色分别表示TP、FP及FN。局部图采用包含参考和两种预测全部前景的共同ROI，IoU为完整评价视角数值。

**Fig. 8 Effect of device-level Gaussian instance representation on relational retrieval regions.** Availability-matched coarse candidates and refined instances are compared under identical matched identities, spatial relations, and availability conditions. Rows show Q007 (frame_000185) and Q011 (frame_000177). Columns present SAM-assisted references, coarse candidates, and refined instances. Green, orange, and purple indicate TP, FP, and FN. Each shared ROI contains all reference and predicted foreground pixels; IoUs are computed over the full evaluation view.

进一步放宽实例可用性条件，允许全部33个设备的粗候选参与返回时，投影mIoU和Recall分别达到68.07%和90.94%，高于完整方法，而Precision为72.51%。该配置同时改变了成员选择和可返回设备范围，因此不能作为精细成员筛选的单因素消融。结果说明，粗空间先验已经具备较强的目标覆盖能力，在当前评价条件下，精细实例表达并未获得全面的指标优势。其主要作用在于减少非目标区域响应并提供具有唯一设备归属的三维高斯成员；在重建缺失或设备结构复杂的情况下，仍需改善目标成员的保留能力。

### 4.5 三维实例输出与在线检索效率

图9展示Q006的三维输出。一次查询返回O07的27 176个固定高斯成员，斜视及侧视均采用同一成员集合进行完整场景投影和独立渲染，无需重复查询或分割。该图展示实际三维输出形式，不作为跨视角准确率评价。

![图9 关系检索结果的多视角三维表达](./figures/Fig09_Multiview_Relational_Retrieval.png)

**图9 关系检索结果的多视角三维表达。** 两列为斜视、侧视，上行为完整场景，下行为独立实例。O28†仅表示参照粗范围；独立实例裁剪并放大显示。

**Fig. 9 Multi-view 3D representation of a relational retrieval result.** Columns show oblique and side views. The top row shows the full scene; the bottom shows the cropped and enlarged isolated instance. O28† denotes only its coarse extent.

表5比较各方法的在线查询和两个固定视角的输出耗时。实验使用同一RTX A6000 GPU，每条查询预热1次，进行3次CUDA同步测量，取中位数后对25条查询平均，不计模型加载及文件导出。本文在线查询耗时为2.58 ms，端到端计算耗时为20.07 ms。由于关系和设备高斯成员已在离线阶段建立，且主评价查询直接命中已知类别别名，在线阶段主要执行目录匹配、关系筛选及索引访问。LangSplat查询阶段还包含文本编码、像素特征解码及后处理，因此表5反映各方法在本次实际查询与输出协议下的计算差异，而非相同中间表示或相同监督条件下的纯算法速度比较。

**表5 各方法的在线检索效率**

**Table 5 Online retrieval efficiency of the compared methods**

| 方法 | 在线查询/ms ↓ | 两视角渲染/ms ↓ | 端到端计算/ms ↓ |
|:--|--:|--:|--:|
| LangSplat | 346.61 | 53.79 | 406.72 |
| THGS | 10.73 | 44.89 | 55.57 |
| ReLaGS | 106.59 | 21.30 | 127.79 |
| Ours | **2.58** | **17.45** | **20.07** |

注：25条查询各输出2个938×528视角，各阶段及端到端时间独立测量；不含离线构建、加载和导出。

本文一次性场景共享亲和特征训练耗时1 852.45 s（约30.87 min）。后续设备实例构建复用同一检查点，完成全部33个设备的提取尝试而未增加亲和训练，其中9个既有可用实例的成员保持不变。原始场景重建、设备粗先验准备及离线实例提取均具有额外成本，由于其他方法历史离线记录不完整，本文仅对在线检索效率进行统一比较。

### 4.6 局限性

本文存在以下局限。首先，方法依赖已知设备身份、类别、粗空间范围及统一工业坐标，关系规则仅覆盖具有明确几何定义的空间关系，尚未验证设备先验误差、场景布局变化及未知设备条件下的性能。其次，复杂设备的局部结构、原始重建缺失以及亲和特征差异可能导致目标成员遗漏，实例可用性目前仍需离线视觉检查和少量提示修正。最后，实验采用单个工业车间、设计查询及SAM辅助参考，评价目标身份与本文方法共享M0先验和关系定义，部分不可靠参考被排除，且部分查询共享设备和相机。外部对比的先验条件与基础场景表示也存在差异。因此，现有结果主要验证已有工业先验条件下的关系引导投影检索表现，尚不能作为独立三维真值精度、开放词汇能力或跨场景泛化能力的证据。

## 5 结束语

本文针对工业场景中同类设备难以区分及粗空间范围不能准确表达高斯实例的问题，提出空间关系引导的三维高斯实例检索方法。利用设备先验建立显式空间关系和高斯成员，并通过设备身份实现关系匹配结果到实际三维实例的映射。实验中，本文投影mIoU和Precision分别达到63.70%和84.33%，同先验条件下关系约束使投影mIoU提高17.18个百分点。精细实例能够减少参考外响应，但存在目标结构损失。后续将结合独立实例标注及更多工业场景，进一步研究先验误差和复杂设备结构对检索的影响。

## 参考文献

[1] TAO F, ZHANG H, LIU A, et al. Digital twin in industry: State-of-the-art[J]. IEEE Transactions on Industrial Informatics, 2019, 15(4): 2405-2415. DOI: [10.1109/TII.2018.2873186](https://doi.org/10.1109/TII.2018.2873186).

[2] BOJE C, GUERRIERO A, KUBICKI S, et al. Towards a semantic Construction Digital Twin: Directions for future research[J]. Automation in Construction, 2020, 114: 103179. DOI: [10.1016/j.autcon.2020.103179](https://doi.org/10.1016/j.autcon.2020.103179).

[3] KERBL B, KOPANAS G, LEIMKÜHLER T, et al. 3D Gaussian splatting for real-time radiance field rendering[J]. ACM Transactions on Graphics, 2023, 42(4): Article 139. DOI: [10.1145/3592433](https://doi.org/10.1145/3592433).

[4] KERR J, KIM C M, GOLDBERG K, et al. LERF: Language embedded radiance fields[C]//Proceedings of the IEEE/CVF International Conference on Computer Vision. 2023: 19729-19739. [Publisher](https://openaccess.thecvf.com/content/ICCV2023/html/Kerr_LERF_Language_Embedded_Radiance_Fields_ICCV_2023_paper.html).

[5] QIN M, LI W, ZHOU J, et al. LangSplat: 3D language Gaussian splatting[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. 2024: 20051-20060. [Publisher](https://openaccess.thecvf.com/content/CVPR2024/html/Qin_LangSplat_3D_Language_Gaussian_Splatting_CVPR_2024_paper.html).

[6] CEN J, FANG J, YANG C, et al. Segment any 3D Gaussians[C]//Proceedings of the AAAI Conference on Artificial Intelligence. 2025, 39(2): 1971-1979. DOI: [10.1609/aaai.v39i2.32193](https://doi.org/10.1609/aaai.v39i2.32193).

[7] DAI S, QU Y, LI Z, et al. Training-free hierarchical scene understanding for Gaussian splatting with superpoint graphs[EB/OL]. 2025. [arXiv:2504.13153](https://arxiv.org/abs/2504.13153).

[8] KOCH S, WALD J, COLOSI M, et al. RelationField: Relate anything in radiance fields[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. 2025: 21706-21716. [Publisher](https://openaccess.thecvf.com/content/CVPR2025/html/Koch_RelationField_Relate_Anything_in_Radiance_Fields_CVPR_2025_paper.html).

[9] XIE Y, ARAFA A, JAVANMARDI A, et al. ReLaGS: Relational language Gaussian splatting[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. 2026: 23826-23836. [Publisher](https://openaccess.thecvf.com/content/CVPR2026/html/Xie_ReLaGS_Relational_Language_Gaussian_Splatting_CVPR_2026_paper.html).

[10] MILDENHALL B, SRINIVASAN P P, TANCIK M, et al. NeRF: Representing scenes as neural radiance fields for view synthesis[C]//European Conference on Computer Vision. 2020: 405-421. DOI: [10.1007/978-3-030-58452-8_24](https://doi.org/10.1007/978-3-030-58452-8_24).

[11] ENGELMANN F, MANHARDT F, NIEMEYER M, et al. OpenNeRF: Open set 3D neural scene segmentation with pixel-wise features and rendered novel views[C]//International Conference on Learning Representations. 2024. [arXiv:2404.03650](https://arxiv.org/abs/2404.03650).

[12] YE M, DANELLJAN M, YU F, et al. Gaussian grouping: Segment and edit anything in 3D scenes[C]//European Conference on Computer Vision. 2024: 162-179. DOI: [10.1007/978-3-031-73397-0_10](https://doi.org/10.1007/978-3-031-73397-0_10).

[13] KIRILLOV A, MINTUN E, RAVI N, et al. Segment anything[C]//Proceedings of the IEEE/CVF International Conference on Computer Vision. 2023: 4015-4026. [Publisher](https://openaccess.thecvf.com/content/ICCV2023/html/Kirillov_Segment_Anything_ICCV_2023_paper.html).

[14] RADFORD A, KIM J W, HALLACY C, et al. Learning transferable visual models from natural language supervision[C]//Proceedings of the 38th International Conference on Machine Learning. PMLR, 2021, 139: 8748-8763. [Publisher](https://proceedings.mlr.press/v139/radford21a.html).

[15] 周浩, 罗廷金, 崔国恒. 结合对象属性识别的图像场景图生成方法研究[J]. 计算机科学, 2024, 51(11): 205-212. DOI: [10.11896/jsjkx.230900013](https://doi.org/10.11896/jsjkx.230900013).

[16] GU Q, KUWAJERWALA A, MORIN S, et al. ConceptGraphs: Open-vocabulary 3D scene graphs for perception and planning[C]//IEEE International Conference on Robotics and Automation. 2024: 5021-5028. DOI: [10.1109/ICRA57147.2024.10610243](https://doi.org/10.1109/ICRA57147.2024.10610243).

[17] HUANG B, YU Z, CHEN A, et al. 2D Gaussian splatting for geometrically accurate radiance fields[C]//ACM SIGGRAPH 2024 Conference Papers. 2024. DOI: [10.1145/3641519.3657428](https://doi.org/10.1145/3641519.3657428).

[18] YESHWANTH C, LIU Y C, NIEßNER M, et al. ScanNet++: A high-fidelity dataset of 3D indoor scenes[C]//Proceedings of the IEEE/CVF International Conference on Computer Vision. 2023: 12-22. DOI: [10.1109/ICCV51070.2023.00008](https://doi.org/10.1109/ICCV51070.2023.00008).

## 补充材料

### 补充图S1 逐查询投影IoU分布

![图S1 各方法的逐查询IoU分布](./figures/FigS01_Query_Performance_Distribution.png)

**图S1 各方法的逐查询IoU分布。** 每种方法包含全部23条有效查询，散点表示单条查询的平均投影IoU，箱体为第一至第三四分位数，中线为中位数，菱形为均值，须线为1.5倍四分位距内的实际极值。散点仅在横向作显示抖动。

**Fig. S1 Query-wise distribution of projection IoU.** All 23 evaluated queries are shown for each method. Boxes span the first to third quartiles, center lines indicate medians, diamonds indicate means, and whiskers extend to observations within 1.5 IQR. Points are jittered horizontally only.

### 补充图S2 同类设备在不同关系条件下的筛选结果

![图S2 同类别设备在不同关系条件下的判定余量与目标集合](./figures/FigS02_Query_Conditioned_Target_Sets.png)

**图S2 同类别设备在不同关系条件下的判定余量与目标集合。** (a) Q006，多层料架右侧的物料车，返回O07；(b) Q013，分隔式料架前方的物料车，返回O27；(c) Q024，工作台附近的物料车，返回O30与O32。各图采用相同6个物料车候选及其身份顺序。红色表示正余量及匹配目标，灰色表示不满足关系的候选，虚线为零判定边界。余量采用SfM相对单位，仅用于解释各自的几何判定条件，不作为不同关系之间的统一置信度。

**Fig. S2 Relation decision margins and query-conditioned target sets within the same equipment category.** (a) Q006: carts to the right of multi-tier racks, returning O07; (b) Q013: carts in front of compartmented racks, returning O27; (c) Q024: carts near workbenches, returning O30 and O32. All panels share the same six cart identities and order. Red indicates positive margins and selected targets, gray denotes rejected candidates, and the dashed line marks the zero decision boundary. Margins are in relative SfM units and are not cross-relation confidence scores.

### 补充图S3 设备高斯成员提取过程

![图S3 工业设备高斯实例的实际提取过程](./figures/FigS03_Equipment_Instance_Extraction.png)

**图S3 工业设备高斯实例的实际提取过程。** 以多层料架O09为例：(a)(b) 两个真实训练参考视角（frame_000295、frame_000296），绿色为提示掩膜，黄色点为实际使用的正提示；(c) 粗候选高斯；(d) 尺度门控亲和度响应；(e) 最终精细实例；(f) 未保留高斯集合。(c)—(f)采用相同斜视相机及裁剪范围，亲和度色标为0～1，阈值为0.85。未保留集合包含冲突分配的影响，不等同于背景真值。

**Fig. S3 Actual extraction of an equipment Gaussian instance.** Multi-tier rack O09: (a,b) two real training reference views with prompt masks in green and accepted positive points in yellow; (c) coarse candidates; (d) gated affinity response; (e) final refined instance; (f) excluded Gaussian subset. Panels (c–f) share the same oblique camera and crop. Affinities range from 0 to 1, with threshold 0.85. Exclusions include inter-instance conflict assignment and are not background ground truth.

