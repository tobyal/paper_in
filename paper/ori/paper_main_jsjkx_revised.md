# 面向工业场景的空间关系引导三维高斯实例检索方法

**Spatial Relation-Guided 3D Gaussian Instance Retrieval for Industrial Scenes**

## 摘要

工业场景世界模型中的对象级查询需要根据设备类别及空间关系定位目标，并获取其对应的三维实例。针对同类工业设备语义相近导致的实例定位歧义，以及设备粗空间范围难以准确表达独立高斯实例的问题，提出一种工业先验引导的空间关系三维实例检索方法。该方法利用设备身份建立空间属性与高斯成员之间的关联，将关系约束下的设备定位与目标高斯实例表达相结合。首先，依据设备粗空间范围限定高斯候选，利用多视角互补提示及场景共享的尺度门控亲和特征提取设备高斯成员；其次，在统一工业坐标系下基于设备粗空间属性建立显式空间关系，通过关系三元组筛选目标设备并返回其关联的高斯集合。在包含33个设备的真实工业车间中，采用统一关系查询及SAM辅助参考掩膜开展投影评价。结果表明，在23条有效查询上，所提方法的投影mIoU为63.70%，较所选外部方法的最高值提高42.83个百分点；在相同设备先验及精细实例条件下，空间关系约束使投影mIoU提高17.18个百分点、Precision提高25.15个百分点。相同可用性条件下的精细实例表达使Precision提高14.00个百分点，但存在目标结构保留损失。实验结果表明，利用已有工业设备先验能够减少关系检索中的同类设备混淆，并支持从设备空间身份到实际三维高斯实例的检索。

**关键词：** 工业场景；三维高斯溅射；空间关系；实例检索；工业先验

## Abstract

Object-level querying in industrial scene world models requires identifying equipment through category and spatial relations and retrieving its corresponding 3D instance. Repeated equipment appearances introduce ambiguity in instance localization, while coarse equipment extents do not necessarily represent independent Gaussian instances. This paper proposes an industrial prior-guided method for spatial relation-based 3D Gaussian instance retrieval. The method associates equipment-level spatial attributes with Gaussian memberships through shared equipment identities, linking relation-constrained equipment localization to Gaussian-level instance representation. First, coarse equipment extents constrain Gaussian candidates, and complementary multi-view prompts and scene-shared scale-gated affinity features are used to extract equipment Gaussian memberships. Second, explicit relations are derived from coarse equipment geometry in a unified industrial coordinate system. A relational triplet selects matching equipment identities and retrieves their associated Gaussian subsets. Experiments are conducted in a real industrial workshop containing 33 equipment instances using common relational queries and SAM-assisted reference masks for projection-based evaluation. Over 23 evaluable queries, the proposed method achieves a projection mIoU of 63.70%, exceeding the highest score among the selected external baselines by 42.83 percentage points. Under the same equipment priors and refined instances, spatial relation constraints improve projection mIoU by 17.18 percentage points and precision by 25.15 percentage points. Compared with availability-matched coarse candidates, refined instance representation improves precision by 14.00 percentage points, with a trade-off in target structure retention. The results demonstrate how available industrial equipment priors can reduce confusion among same-category devices and connect equipment-level relational queries to actual 3D Gaussian instances.

**Keywords:** Industrial scenes; 3D Gaussian Splatting; Spatial relations; Instance retrieval; Industrial priors

## 1 引言

工业场景世界模型通过关联生产环境中的物理设备、空间信息和语义属性，为工业对象定位与场景理解提供基础[1-2]。在工业车间中，设备通常按照生产、装配及物料存储需求重复布置，操作者所需的对象并非总是某一类别的全部设备，而可能是满足特定空间条件的一个或多个设备。例如，查询“多层料架右侧的物料车”时，需要依据物料车与料架的相对位置确定具体目标，并获得目标在三维场景中的实例区域。因此，如何将包含空间关系的对象描述映射为相应三维实例，是工业场景实现对象级空间语义访问的一个关键问题。

三维高斯溅射（3D Gaussian Splatting，3DGS）[3]以显式高斯基元表示场景几何及外观，为三维区域提取与多视角表达提供了基础。LERF[4]、LangSplat[5]等方法将语言相关特征融入三维表示，实现文本引导的语义区域查询；SAGA[6]与THGS[7]进一步利用分割监督和高斯组织建立对象级或多粒度场景表示。RelationField[8]通过隐式关系特征场建立对象间语义联系，ReLaGS[9]结合层次化高斯实例与显式场景图，实现关系三元组引导的三维实例分割。这些研究将三维查询从单对象语义匹配扩展到具有对象关系约束的实例定位，为工业场景关系检索提供了技术基础。

然而，工业场景中的关系引导实例检索面临两个相互关联的问题。其一，工业设备具有重复布局和相似外观，同一类别描述往往对应多个实例。将目标、关系及参照对象的描述整体映射至语言特征空间，可能同时响应多个同类设备甚至参照对象，而设备间的方向关系还需要具有一致的空间参考。其二，即使能够确定目标设备的身份和粗空间位置，目标的实际高斯成员仍需进一步确定。装配夹具台由底座、支架、夹具及工件等多个组成区域构成，料架具有镂空结构和内部物料，粗空间范围可能包含邻近设备及背景基元，局部视觉分组也可能仅对应设备的部分结构。因此，类别匹配和空间位置确定并不等价于独立三维实例检索，后者还要求建立设备身份与高斯成员之间的明确对应关系。

与需要从观测数据中同时发现对象及其关系的通用场景理解任务相比，部分工业车间具有已有的设备目录、粗空间标注及场景方向信息。此类信息能够确定设备粒度并为关系判定提供空间依据，但不能直接替代精细三维实例。本文据此将设备层的关系定位与高斯层的区域表达分别组织：利用已知设备身份及粗空间范围确定设备候选，并通过多视角互补的亲和特征选择建立高斯成员关联；依据统一工业坐标和设备粗空间属性构建显式关系，在设备层完成关系三元组匹配，再利用设备身份获取对应高斯集合。这一设计使空间关系的判定不依赖精细高斯集合的局部几何范围，同时能够明确区分匹配到目标设备与获得可用三维区域两种结果。

本文主要贡献如下：

1. 提出工业先验约束的设备级高斯实例表达机制。以已有设备身份和空间范围约束实例粒度，结合多视角互补提示和场景共享亲和特征建立设备身份与高斯成员之间的关联，为关系查询提供可直接访问的三维区域。
2. 提出设备级空间关系约束的三维实例检索机制。在统一工业坐标系下利用粗空间属性建立显式关系，将类别候选匹配、参照约束及目标设备筛选与高斯成员映射相结合，实现面向同类设备区分的关系引导检索。

在真实工业车间中，参考ReLaGS的关系引导实例分割任务设置，开展统一关系查询下的整体对比及相同工业先验下的机制消融，并分析关系筛选过程、精细实例表达和三维输出特性。

## 2 相关工作

### 2.1 三维高斯语义表达与实例提取

神经辐射场（Neural Radiance Fields，NeRF）[10]和3DGS等三维场景表示方法通过多视角图像建立可渲染的场景模型。在此基础上，LERF利用语言特征与空间位置之间的对应关系支持开放词汇查询，OpenNeRF[11]将像素级视觉语义特征关联至三维辐射场，LangSplat通过语言特征压缩与高斯特征渲染实现文本引导的三维场景查询。上述方法为在三维场景中定位语义相关区域提供了有效途径，但类别相关响应可以覆盖多个具有相似外观的对象，尚需进一步组织具有明确身份的实例。

Gaussian Grouping[12]利用Segment Anything Model（SAM）[13]生成的掩膜监督高斯身份编码；SAGA利用尺度感知对比学习在共享高斯场中建立亲和特征，并通过指定尺度及二维提示选择对应三维基元；THGS基于高斯超点图组织空间紧凑、语义相关的层次化区域。此类方法支持三维对象提取及多粒度查询，但其对象粒度通常由视觉观测、提示或聚合机制确定。本文利用工业设备的已有身份和粗空间范围约束对象粒度，并复用SAGA的共享亲和特征学习机制，通过多视角提示建立设备级高斯成员。CLIP[14]视觉语言特征用于补充既有设备类别的语义访问，设备身份及类别由工业先验提供。

### 2.2 三维场景关系建模与关系引导实例检索

场景图通过节点及关系边表达对象间结构化语义联系。文献[15]将对象属性信息引入图像场景图生成，利用对象上下文辅助关系识别；ConceptGraphs[16]将视觉语义特征与三维对象关联，支持开放词汇场景理解和任务查询。面向关系引导的三维对象检索，RelationField通过多模态关系监督建立隐式关系特征场，ReLaGS利用层次化高斯实例、语言特征及关系预测建立显式关系场景图，实现由主体、谓词和客体组成的三元组查询。两类方法分别从连续空间特征和结构化对象表示出发，将对象语义与关系条件共同用于三维实例定位。

本文与上述研究具有共同的关系引导实例检索目标，但考虑不同的信息条件。工业设备的类别、身份及粗空间位置可以作为已知输入，左、右、前、后及邻近等关系能够在统一工业坐标系下给出明确几何定义。基于此，本文将显式关系组织在设备身份层，将可检索区域组织在高斯成员层，通过共享设备身份建立二者对应。与重新发现场景对象及学习多样化关系的通用方案相比，该设计重点利用已有工业空间信息实现指定关系条件下的实例检索。

## 3 本文方法

### 3.1 问题定义与总体框架

设已重建的三维高斯场景为$\mathcal G=\{g_j\}_{j=1}^{N}$，其中$g_j=(\boldsymbol\mu_j,\boldsymbol\Sigma_j,\alpha_j,\mathbf h_j)$包含高斯中心、协方差、透明度及外观属性。场景具有已配准的图像观测及相机参数$\mathcal V=\{(I_v,K_v,T_v)\}$。定义工业设备先验为

$$
\mathcal P=\{(id_i,c_i,B_i)\}_{i=1}^{n},\qquad q=\langle s,p,o\rangle, \tag{1}
$$

其中$id_i$为设备身份，$c_i$为已知类别，$B_i$为工业坐标系下的有向包围框（Oriented Bounding Box，OBB）；$q$为关系查询，$s$、$p$和$o$分别表示目标描述、空间关系及参照描述。设备先验由已有人工粗标注提供，设备范围不等同于精细实例区域。本文在固定原始高斯场景的条件下，求取满足查询的设备索引集合$\mathcal I(q)$及其对应的可用高斯集合$\widehat{\mathcal G}_q$。

本文将目标检索分为两个具有明确分工的表示层次。设备层以身份、类别和粗空间属性建立关系约束，负责确定应当检索的设备；高斯层以实际高斯成员表达设备已重建的结构，负责返回对应的三维区域。二者通过设备身份关联。离线阶段利用工业先验及共享亲和特征构建设备高斯实例，同时依据粗空间属性构建设备关系图；在线阶段根据查询三元组匹配设备并访问其对应高斯成员。该组织方式使关系计算使用相对固定的设备先验，而实例输出可以保留实际提取结果及可用状态。总体框架如图1所示。

<!-- FIGURE_INSERT: 最终图1；文件：./figures/Fig01_Overall_Framework.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图1 工业先验引导的空间关系三维实例检索框架](./figures/Fig01_Overall_Framework.png)

**图1 工业先验引导的空间关系三维实例检索框架。** 已有工业设备先验分别约束设备级高斯实体表达与空间关系构建。上分支利用多视角互补提示访问一次性训练并冻结的场景共享亲和特征，通过设备尺度门控与多提示最大亲和选择建立设备身份与高斯成员的关联；下分支直接根据粗包围框在统一工业坐标下的空间范围构建显式关系，不使用精细实例重新估计关系。两分支通过设备ID形成统一三维空间关系图。O09展示真实候选、提示、亲和度及实例结果，彩色向量条为机制示意。中心保留33个设备的真实布局，仅标注代表性身份与关系；*表示局部可用，†表示不计入正式精细实例的展示代理。在线Q006通过类别及关系匹配确定O07，并返回其固定三维高斯成员；图中仅展示6条实际匹配边中的2条。工业+X、+Y、+Z分别表示右、前、上，空间属性小图中的⊙表示+Z朝向图面外。

**Fig. 1 Framework of industrial prior-guided spatial relation-based 3D instance retrieval.** Industrial equipment priors constrain Gaussian entity representation and spatial relation construction in two offline branches. The upper branch accesses a once-trained, frozen scene-shared affinity field through complementary multi-view prompts; equipment-scale gating and maximum affinity over prompts associate equipment identities with Gaussian members. The lower branch directly constructs explicit relations from coarse-box extents in the industrial frame, without re-estimating relations from refined instances. The branches are joined by equipment ID into a unified 3D spatial relation graph. O09 shows actual candidates, prompts, affinity responses and an extracted entity; colored feature bars are mechanism schematics. The center retains the true layout of all 33 devices, with representative identities and relations labeled; * denotes partial availability and † denotes display proxies excluded from reliable fine instances. Online query Q006 matches O07 and retrieves its fixed 3D Gaussian membership; only two of six actual matched edges are shown. Industrial +X, +Y and +Z denote right, front and up; the circled dot in the spatial-attribute inset denotes +Z out of the plane.

### 3.2 工业先验约束的设备级高斯实例表达

#### 3.2.1 设备空间约束与多视角互补提示

已有设备空间范围能够为三维实例提供设备级粒度约束，但包围框内部可能同时存在目标结构、相邻设备及背景基元。设$T_{\mathrm{ind}}$为由场景原始坐标到统一工业坐标的变换，$B_{\mathrm{scene}}$为工业场景范围。根据高斯中心与设备空间先验的包含关系构建粗候选集合：

$$
\mathcal C_i=\{g_j\in\mathcal G\mid T_{\mathrm{ind}}(\boldsymbol\mu_j)\in B_i\cap B_{\mathrm{scene}}\}. \tag{2}
$$

式(2)通过空间先验限定设备成员的搜索范围，使后续特征匹配在指定设备的候选内执行。对于包含多种局部结构的设备，仅依赖某一参考图像的提示可能遗漏其他可见组成部分，因此进一步从既有训练图像及完整场景的虚拟渲染观测中选取参考视角，以形成具有互补性的设备相关提示。

设$A_{iv}$为设备$i$的候选高斯在完整场景中可见贡献超过指定阈值的像素数，$u_{iv}$为视角$v$相对于已选视角新增的可见候选高斯比例，$d_v$为该视角与已选视角之间的最小方向夹角除以$\pi$。采用贪心策略选择参考视角，其评分为

$$
J_i(v)=\gamma_v\left[0.50\sqrt{\frac{A_{iv}}{A_{\max}}}+0.35\min(3u_{iv},1)+0.15\min(3d_v,1)\right], \tag{3}
$$

其中$A_{\max}$为当前可选视角中的最大有效像素数，首次选择时令$d_v=1$，真实观测及虚拟观测的权重$\gamma_v$分别为1.12和1。该评分综合考虑可见区域大小、已有观测之外的三维候选覆盖以及观察方向差异。对每个设备最多选择3个真实参考视角和2个虚拟参考视角，并根据实际有效观测确定提示数量。

在选定参考视角中，将设备OBB投影至图像生成框提示，结合候选高斯的可见贡献获得SAM掩膜候选。依据SAM预测质量、框外比例及掩膜与候选贡献的一致性筛选参考区域；在有效掩膜与高贡献区域的交集中，通过距离变换选择内部像素，并在划分的图像子区域内选取空间分散的正提示点。由此得到设备相关的多视角提示集合$\mathcal T_i$。不同提示可以对应设备的不同可见部位，而式(2)提供共同的设备级空间限制。对于少数难以获得可靠提示的设备，允许经过记录的离线视觉检查及有限提示修正。

#### 3.2.2 共享亲和特征引导的高斯实例关联

采用SAGA[6]的尺度感知亲和特征学习机制，在固定原始高斯几何及外观的基础上，为各基元附加32维亲和特征$\mathbf f_j$。使用多视角SAM区域及由深度反投影获得的区域尺度进行对比学习，并沿用其局部近邻平滑及尺度门控训练方式。训练区域尺度由区域反投影点集$\mathcal X$的空间分布计算为$2\|\operatorname{Std}(\mathcal X)\|_2$。场景共享亲和特征只训练一次，不同设备依据自身尺度和提示调用同一特征场。

设设备OBB的三轴尺寸为$\mathbf b_i$，用其对角线长度除以$\sqrt{3}$近似设备尺度。利用训练区域尺度分布的分位数映射$Q$及冻结尺度门控函数$h$，获得设备对应的通道权重$\mathbf w_i$。从参考视角的亲和特征渲染图中读取提示点特征$\mathbf t_{ik}$，定义设备相关亲和度为

$$
\begin{aligned}
\mathbf w_i&=h\left(Q\left(\frac{\|\mathbf b_i\|_2}{\sqrt 3}\right)\right),\\
S_i(g_j)&=\max_{k\in\mathcal T_i}\frac{1+\cos(\mathbf w_i\odot\mathbf f_j,\mathbf w_i\odot\mathbf t_{ik})}{2},\\
\mathcal G_i^{\mathrm{pre}}&=\{g_j\in\mathcal C_i\mid S_i(g_j)>\tau_a\}.
\end{aligned} \tag{4}
$$

其中$\odot$表示逐通道乘法，$\tau_a$为亲和度阈值。式(4)同时利用设备尺度、粗空间约束及多个提示的局部特征：候选范围限制目标粒度，多个提示的最大相关性使符合任一有效提示的候选基元具有被保留的机会，从而适应由多个局部区域组成的设备表达。本文取$\tau_a=0.85$。当多个设备选择了同一高斯时，在相应候选设备间依据已存储亲和度的最大值分配唯一成员身份；分数相同时采用固定设备顺序。该步骤用于消除成员重复，跨设备尺度门控的分数并非经统一校准的归属概率。

将最终高斯成员与原设备身份进行关联，定义设备实例为

$$
E_i=(id_i,c_i,B_i,\mathcal G_i,a_i),\qquad a_i\in\{0,1\}. \tag{5}
$$

其中$\mathcal G_i$为完成亲和筛选和冲突分配后的高斯集合，$a_i$为离线质量检查所记录的精细实例可用标记。可用实例包括能够表达目标身份的局部重建结果；对于存在明显结构混杂而暂不适于精细输出的设备，保留其身份、类别和粗空间属性。该表示将设备管理粒度与实际重建成员联系起来，使后续关系检索能够通过设备身份访问对应高斯子集，而不需要在每条查询中重新执行实例提取。

为建立类别描述与已有设备目录的对应，采用类别名称及别名匹配，并以CLIP[14]文本和视觉原型补充受支持的英文描述匹配。文本原型由类别名称、英文别名及外观描述的归一化特征聚合获得；视觉原型由训练图像中代表性设备框裁剪的特征聚合获得。同类别设备共享语义原型，但各自保留独立身份、粗空间范围及高斯成员。

### 3.3 设备级空间关系约束的三维实例检索

#### 3.3.1 统一工业空间关系表达

设备的高斯成员可能仅覆盖其部分已重建结构，其几何边界及中心会受到观测缺失和亲和筛选的影响。因此，本文采用已有设备粗空间属性作为关系判定依据，而不使用式(5)中的精细高斯集合重新估计关系几何。设工业坐标系的$+X$、$+Y$和$+Z$分别指向右、前和上，将设备$i$的OBB角点投影至相应坐标轴，得到各方向的轴对齐范围$[\mathbf l_i,\mathbf u_i]$。

对于不同设备$i,j$，采用空间范围之间的轴向间隔判定方向关系：

$$
\begin{aligned}
(i,\mathrm{left\_of},j)&\iff u_i^x<l_j^x-\varepsilon,\\
(i,\mathrm{right\_of},j)&\iff l_i^x>u_j^x+\varepsilon,\\
(i,\mathrm{in\_front\_of},j)&\iff l_i^y>u_j^y+\varepsilon,\\
(i,\mathrm{behind},j)&\iff u_i^y<l_j^y-\varepsilon.
\end{aligned} \tag{6}
$$

其中$\varepsilon$为方向间隔阈值。相较于直接比较中心位置，该定义要求设备在指定方向上具有明确的范围间隔，且左右、前后关系互为逆关系。关系方向始终相对于工业坐标系，不随观察视角变化。为考虑设备尺寸对邻近判定的影响，定义轴对齐范围的三维间隔为

$$
d_{ij}=\left\|\max(\mathbf l_j-\mathbf u_i,\mathbf l_i-\mathbf u_j,\mathbf 0)\right\|_2,\qquad
(i,\mathrm{near},j)\iff d_{ij}<\delta . \tag{7}
$$

最大值按分量计算；范围重叠时该间隔为0。本文取$\varepsilon=0.02$、$\delta=0.35$，均为未标定的SfM相对尺度单位。另可依据设备OBB中心距离，在指定目标类别中求取到各参照设备的最近对象，保留$10^{-6}$容差内的并列结果。该最近关系是类别内距离排序，与式(7)的邻近阈值判定不同，仅作为扩展查询功能。

依据上述规则构建显式设备关系图$\mathcal H=(\mathcal E,\mathcal R)$，其中$\mathcal E=\{E_i\}_{i=1}^{n}$为全部已知设备节点，$\mathcal R$为满足定义的有向三元组集合。一个设备对可同时具有多种空间关系。所有设备均参与关系判定，包括精细实例暂不可用的设备。由此，空间关系的定义与高斯成员可用性保持分离，关系层通过固定身份与实例层建立对应。

设备空间属性与高斯实例通过身份解耦关联的机制如图2所示。

<!-- FIGURE_INSERT: 最终图2；文件：./figures/Fig02_Decoupled_Relation_Instance_Mechanism.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图2 设备空间关系与高斯实例的解耦关联机制](./figures/Fig02_Decoupled_Relation_Instance_Mechanism.png)

**图2 设备空间关系与高斯实例的解耦关联机制。** 设备实体通过统一身份关联粗空间属性与高斯成员。空间关系根据固定工业坐标系下的粗空间范围构建，与精细高斯实例的可用状态分开组织。在设备先验及关系规则保持不变的条件下，即使高斯实例仅部分可用或不可用，对应设备节点及其空间关系仍可保留。左右两侧为不同实例可用状态的抽象示意，不代表实际处理前后对比或独立鲁棒性实验。图中 $\mathcal R=\Phi(\{B_i\})$ 的 $\Phi$ 表示固定工业坐标系及既定几何关系规则下的关系构建过程；$E_B\rightarrow E_A$ 表示“right of”，B与C之间的无向连接表示对称的“near”关系。右侧A、B分别为Available和Partial，均对应 $a_i=1$；C为Unavailable，对应 $a_C=0$。C的空框及短横线仅表示无可返回精细实例，不表示诊断性高斯结果为空。中央节点采用抽象关系图布局，不代表实际几何空间位置。

**Fig. 2 Identity-linked decoupling of spatial relations and Gaussian instances.** Equipment entities link coarse spatial attributes and Gaussian members through a common identity. Spatial relations are constructed from coarse spatial extents in a fixed industrial coordinate system and are organized separately from fine-instance availability. With equipment priors and relation rules held fixed, equipment nodes and their relations can be retained even when fine Gaussian instances are only partially available or unavailable. The two sides are abstract availability-state examples, not an actual before/after processing comparison or an independent robustness experiment. In $\mathcal R=\Phi(\{B_i\})$, $\Phi$ denotes relation construction under the fixed industrial coordinate system and established geometric rules. The directed edge $E_B\rightarrow E_A$ expresses “right of”; the undirected B–C edge expresses the symmetric “near” relation. On the right, Available A and Partial B both have $a_i=1$, while Unavailable C has $a_C=0$. The empty box and dash for C indicate no returnable fine instance, not an empty diagnostic Gaussian record. Central node positions form an abstract graph layout rather than a metric spatial arrangement.

#### 3.3.2 关系约束下的目标实例映射

对于查询$q=\langle s,p,o\rangle$，首先根据目标和参照描述匹配已有设备身份或类别。令$\mathcal M(\cdot)$为目录匹配函数，对已知名称及别名直接返回相应设备集合；对于受支持的未列入别名的英文类别描述，利用CLIP文本特征与类别文本、视觉原型的加权相似度进行匹配，并根据预设匹配条件返回相应类别或拒识状态。主评价查询使用已知类别名称，因而可以直接确定类别候选。目标与参照设备集合及关系筛选结果定义为

$$
\begin{aligned}
C_s&=\mathcal M(s),\quad C_o=\mathcal M(o),\\
\mathcal I(q)&=\{i\in C_s\mid\exists j\in C_o,\ (i,p,j)\in\mathcal R\}.
\end{aligned} \tag{8}
$$

式(8)要求目标类别候选与至少一个匹配参照满足指定关系。在存在多个同类参照时采用并集语义，因此查询既可返回唯一设备，也可返回多个满足条件的设备。通过设备级关系筛选，类别相同但空间条件不同的实例得到区分。

在确定匹配设备集合后，利用式(5)中的身份关联获取实际高斯成员，输出为

$$
\widehat{\mathcal G}_q=\bigcup_{i\in\mathcal I(q),\ a_i=1}\mathcal G_i,\qquad
\mathcal U(q)=\{i\in\mathcal I(q)\mid a_i=0\}. \tag{9}
$$

其中$\widehat{\mathcal G}_q$为可返回的三维实例集合，$\mathcal U(q)$记录满足关系但精细实例不可用的设备。对于此类设备，保留其身份和粗位置，而不以其他设备替换目标。由此，查询从类别及关系描述映射至设备身份，再由身份映射至实际高斯成员。由于各设备的实例表达及关系在离线阶段建立，在线检索仅涉及目录匹配、关系筛选与索引访问，同一查询返回的高斯集合可直接用于不同视角的渲染。

## 4 实验与结果分析

### 4.1 实验设置

**（1）工业场景与设备先验。** 实验选取一个包含装配、物料存储及生产辅助设施的真实工业车间，以已有三维高斯场景作为共同空间参考。场景包含1 828 777个原生高斯基元及350张配准RGB图像，其中306张为训练观测，44张为本次检索评价的留出观测。该划分用于亲和特征构建、提示及检索评价，原始高斯场景已在本研究之前完成重建。已有粗标注（M0 r29）提供33个设备的身份、类别、OBB及统一工业坐标系，包括物料车6个、装配夹具台3个、带黑色工件的夹具台5个、多层料架9个、蓝色箱组3个、立式移动冷风机3个、工作台2个及分隔式料架2个。该先验保持原有草稿标注状态，作为方法输入而非独立精细真值。图3展示代表性真实RGB及同一视角下的原始三维高斯场景与设备粗空间先验。

<!-- FIGURE_INSERT: 最终图3；文件：./figures/Fig03_Industrial_Scene_and_Priors.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图3 工业场景及设备空间先验](./figures/Fig03_Industrial_Scene_and_Priors.png)

**图3 工业场景及设备空间先验。** (a) 代表性真实工业场景RGB；(b) 同一相机下的原始三维高斯场景及33个设备的粗包围框。边框采用设备身份颜色；该图展示实验输入与M0粗空间先验，不表示精细实例真值或关系检索结果。

**Fig. 3 Industrial scene and equipment spatial priors.** (a) Representative real industrial RGB observation; (b) the native 3D Gaussian scene and coarse boxes of 33 equipment identities under the same camera. Box colors encode equipment identities. These are experimental inputs and coarse M0 spatial priors, not fine-instance ground truth or retrieval results.

**（2）对比方法及查询设置。** 参考ReLaGS[9]第4.2节的关系引导主体实例分割任务，选取LangSplat[5]、THGS[7]和ReLaGS[9]开展实际工业场景下的对比。LangSplat采用已有语言高斯模型和原有语义响应流程；THGS在已有2D Gaussian Splatting（2DGS）[17]场景及训练图像语义特征上构建层次化高斯表示；ReLaGS沿用其层次实例、语义及关系预测方法，并对关系几何输入进行全局工业方向对齐。LangSplat和THGS接收完整英文关系描述，ReLaGS及本文采用相应关系三元组。外部方法均保留各自原有查询规则，未引入本文设备身份、类别及粗框先验；ReLaGS仅共享全局方向标定。因而该实验属于已有工业先验条件下与现有方法直接应用的比较，而各机制的作用通过相同先验下的消融进一步评价。

根据车间设备分布设置左侧、右侧、前方、后方和邻近5种关系，每种5条查询，共25条，覆盖8种目标类别。各查询不使用人工设备编号，优先考察同类设备能够通过关系条件区分的情况，并在方法预测前固定每条查询的2个真实留出视角，共50个查询—视角组合，涉及29个不同相机。所有方法采用相同相机及938×528评价分辨率。目标定义采用满足至少一个参照设备的集合语义，各外部方法保持其原有返回规则。该集合用于评价当前场景中的关系区分任务。

**（3）投影评价及参考掩膜。** ReLaGS在ScanNet++[18]上通过高斯与点云对应关系使用三维标注计算3D mIoU。由于本场景缺少独立精细三维实例真值，且对比方法的基础高斯表示不完全相同，本文在固定真实视角中评价目标可见投影的一致性。对于返回高斯集合的方法，采用完整场景的原生渲染器计算目标成员的像素贡献并二值化：

$$
W_{qv}(\mathbf u)=\sum_{g_j\in\widehat{\mathcal G}_q}a_{jv}(\mathbf u)\prod_{k<j}(1-a_{kv}(\mathbf u)),\qquad P_{qv}(\mathbf u)=\mathbf 1[W_{qv}(\mathbf u)>0.5]. \tag{10}
$$

其中$a_{jv}(\mathbf u)$为高斯在视角$v$的像素$\mathbf u$处的有效投影透明度，乘积考虑完整场景中深度排序在前的所有基元的遮挡。LangSplat使用其原有语义响应及掩膜生成机制。独立实例的无背景渲染仅用于三维展示。

评价参考由留出RGB图像中的SAM辅助分割获得。根据M0设备身份和本文关系定义独立于各方法预测重新确定目标集合，以投影框和必要的正负点提示生成目标可见掩膜，并对明显混入相邻设备或缺失主体区域的结果进行离线视觉检查及有限修订。多目标查询使用各目标掩膜的并集。最终23条查询的44个查询—视角组合进入定量统计；Q005、Q025的两个视角和Q009、Q010各一个视角因参考不可靠而排除。所有方法使用相同有效样本，参考有效但预测为空的样本计零。该参考为SAM辅助参考（Pseudo-GT），未经独立人工精细标注确认，且目标身份与本文共享M0粗先验。

设$R_{qv}$为对应参考掩膜，$P_{qv}$为预测掩膜，交并比（IoU）、查准率（Precision）和查全率（Recall）定义为

$$
\mathrm{IoU}_{qv}=\frac{|P_{qv}\cap R_{qv}|}{|P_{qv}\cup R_{qv}|},\qquad
\mathrm{Precision}_{qv}=\frac{|P_{qv}\cap R_{qv}|}{|P_{qv}|},\qquad
\mathrm{Recall}_{qv}=\frac{|P_{qv}\cap R_{qv}|}{|R_{qv}|}. \tag{11}
$$

空预测的三个指标均记为0。对任意指标$M$，先在查询内部平均有效视角，再对有效查询等权平均：

$$
\overline M=\frac{1}{|\mathcal Q_e|}\sum_{q\in\mathcal Q_e}\frac{1}{|\mathcal V_e(q)|}\sum_{v\in\mathcal V_e(q)}M_{qv}. \tag{12}
$$

其中$\mathcal Q_e$为有效查询集合，$\mathcal V_e(q)$为相应有效视角集合。本文以投影mIoU作为主要评价指标，并报告平均Precision和Recall，分析非目标区域响应和目标区域保留之间的差异。投影指标与ReLaGS原论文的点级3D mIoU属于不同评价空间。

**（4）实现细节。** 实验使用NVIDIA RTX A6000 GPU。共享亲和学习采用SAGA官方训练机制，特征维度为32，近邻数为16，学习率为0.0025，训练10 000次迭代，使用57个真实训练观测及17个已有虚拟训练观测。后续设备提取复用同一特征检查点。新参考视角宽度为960像素，SAM采用ViT-H模型；通常每个有效视角最多选择7个正提示点。粗候选贡献的可见像素阈值为0.65，提示点使用贡献超过0.75的区域；默认掩膜筛选要求SAM预测质量不低于0.72、框外比例不超过0.15，并依据粗候选贡献的一致性进行筛选。少数困难设备采用已记录的参考筛选放宽或视觉提示修正，最终亲和阈值统一为0.85。类别描述辅助匹配使用CLIP ViT-B/16的512维文本及视觉原型，文本与视觉得分权重分别为0.8和0.2。44个留出视角不参与亲和学习、提示及参数选择。全部33个设备均进行提取尝试，依据离线视觉质量记录，20个实例可用、10个局部实例可用、3个精细实例暂不可用。

### 4.2 关系引导三维实例检索整体性能

图4展示由设备级高斯实体及其真实空间关系构成的完整三维场景关系图。33个设备身份中，20个具有可用实例、10个具有局部可用实例，30个实例共包含613,549个原有高斯成员；O06、O11、O28以既有粗候选或诊断高斯的半透明代理实体补充显示，并保留虚线框与†标记；这些代理仅用于可视化，不计入正式精细实例集合。该表达保留设备的原始空间布局，为设备级关系图及检索结果的三维呈现提供基础。

<!-- FIGURE_INSERT: 最终图4；文件：./figures/Fig04_Industrial_Relation_Graph_Enhanced.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图4 工业三维空间关系图及代表性设备关系邻域](./figures/Fig04_Industrial_Relation_Graph_Enhanced.png)

**图4 工业三维空间关系图及代表性设备关系邻域。** 左侧为保留真实空间布局的工业三维场景及代表性空间关系，右侧为O07物料车和O11蓝色箱组的代表性一跳关系邻域。蓝色、橙色和青绿色分别表示左右、前后及邻近关系；方向关系箭头由主体指向参照客体，邻近关系采用无向连接。局部邻域采用抽象图布局，不代表真实几何位置，图中仅展示完整冻结关系图中的部分实际关系。*表示局部可用，†及虚线节点表示精细实例不可用；左侧O06、O11、O28使用已有高斯代理辅助展示，不计入正式可用精细实例。O11虽无可用精细实例，其设备身份与空间关系仍然保留。

**Fig. 4 Industrial 3D spatial relation graph and representative equipment relation neighborhoods.** The left view shows the industrial 3D scene in its true spatial layout with representative relations; the right view shows representative one-hop relation neighborhoods of material cart O07 and blue bin group O11. Blue, orange, and teal encode left/right, front/behind, and near relations, respectively. Directional arrows run from the subject to the reference object; near links are undirected. The abstract neighborhood layouts do not represent true geometric positions, and only selected actual relations from the full frozen graph are shown. An asterisk denotes a partially available instance; a dagger and a dashed node denote an unavailable fine instance. Existing Gaussian proxies visualize O06, O11, and O28 on the left and are excluded from the available fine-instance set. Although O11 has no available fine instance, its equipment identity and spatial relations are preserved.

图4在真实三维设备布局中展示9条代表性空间关系，并展开物料车O07和蓝色箱组O11的代表性一跳关系邻域，分别包含5个和4个邻居。左右、前后及邻近关系分别使用蓝色、橙色和青绿色，方向箭头表达主体至参照客体的语义关系，而非运动方向。O11的精细实例不可用，但设备身份及其空间关系仍保留；局部邻域的抽象布局不表示实际几何位置。完整关系图包含33个节点与2020条有向关系记录，其中五种主要空间关系为1756条，最近关系为264条；关系数量和规则一致性不作为独立关系预测准确率。图5进一步以Q006解释空间关系判定及由类别候选到匹配目标O07的筛选过程，其定量分析见第4.3节。

<!-- FIGURE_INSERT: 最终图5；文件：./figures/Fig05_Relation_Constrained_Selection.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图5 空间关系约束下的同类设备筛选](./figures/Fig05_Relation_Constrained_Selection.png)

**图5 空间关系约束下的同类设备筛选。** Q006为“多层料架右侧的物料车”。(a) 仅类别匹配的实际检索投影；(b) 真实工业X/Y坐标下的关系筛选过程，6个同类候选筛至O07，9个参照候选中6个满足关系；(c) 加入关系后的目标投影。(a)(c)使用相同frame_000321及冻结掩膜，完整视角IoU分别为42.6%与96.0%。(b)黄色表示未选中目标候选、浅青轮廓表示参照候选、较明显青色表示匹配参照、红色表示O07，蓝线为全部6条匹配关系，其中O08关联加粗。下方X范围插图给出$l_{O07}^{x}-u_{O08}^{x}=0.697>0.02$；该判定使用工业X范围间隔而非中心距离，插图的行位置不表示工业Y坐标。

**Fig. 5 Same-category equipment selection under spatial relation constraints.** Q006 asks for a material cart to the right of multi-tier racks. (a) Actual category-only retrieval; (b) filtering in true industrial X/Y coordinates: six target candidates yield O07, while six of nine anchor candidates satisfy the relation; (c) relation-constrained retrieval. Panels (a,c) retain camera frame_000321 and frozen masks, with full-view IoUs of 42.6% and 96.0%. In (b), yellow denotes unselected target candidates, pale cyan outlines anchor candidates, stronger cyan matched anchors, and red O07. Blue lines show all six matched links, emphasizing O08. The X-range inset gives min-X(O07) minus max-X(O08) = 0.697 > 0.02. This tests directional extent separation, not center distance; inset row positions are not industrial Y coordinates.

表1给出了统一关系查询下的整体评价结果。本文在SAM辅助参考下获得63.70%的投影mIoU、84.33%的平均Precision和70.21%的平均Recall。相较所选外部方法中得分最高的LangSplat，投影mIoU提高42.83个百分点。LangSplat和THGS分别获得20.87%和8.68%的投影mIoU，其类别语义响应在当前复合关系描述中可能同时覆盖其他同类设备及参照对象。ReLaGS在当前场景中的投影mIoU为0.35%，有效评价组合中有30个为空预测，反映其原有关系查询机制直接应用到该工业场景时的实际表现。针对其坐标对齐、层次索引及完整场景投影进行了结果一致性复核，未发现明确工程错配。需要指出，表1的性能差异包含设备先验、基础场景表示及检索机制等条件差异，不能直接等同于相同监督条件下的算法收益。

**表1 关系引导工业设备实例检索整体对比**

**Table 1 Overall comparison of relation-guided industrial equipment instance retrieval**

| 方法 | 设备粗先验 | 投影mIoU/% ↑ | Precision/% ↑ | Recall/% ↑ |
|:--|:--:|--:|--:|--:|
| LangSplat | 否 | 20.87 | 29.28 | 36.32 |
| THGS | 否 | 8.68 | 14.40 | 10.16 |
| ReLaGS | 否 | 0.35 | 11.00 | 0.35 |
| Ours | 是 | **63.70** | **84.33** | **70.21** |

注：使用共同的23条有效查询、44个查询—视角组合及SAM辅助参考掩膜；按式(12)统计。外部方法不具有设备级粗先验，基础3DGS/2DGS表示存在差异。

图6选取具有不同设备结构及检索条件的4条查询，比较各方法在固定视角中的实际区域响应。对于工作台左侧的冷风机（Q001），LangSplat和THGS均能有效响应目标设备，本文进一步获得较集中的目标区域，该查询的平均IoU为96.39%。对于物料车左侧的带黑色工件夹具台（Q003），LangSplat同时响应上方料架、箱体及部分夹具，而本文主要返回满足关系条件的目标夹具台，展示视角的IoU由13.1%提高至62.4%。在工作台附近的物料车查询（Q024）中，本文返回符合邻近条件的两个设备。对于工作台后方的蓝色箱组（Q019），由于匹配设备的精细实例不可用，本文在两个评价视角上均未返回精细区域，查询平均IoU为0，而LangSplat和THGS分别达到63.08%和55.66%。这表明关系匹配能够确定设备层目标，但最终区域表达仍依赖高斯实例质量。

<!-- FIGURE_INSERT: 最终图6；文件：./figures/Fig06_Relation_Guided_Qualitative_Comparison.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图6 空间关系引导实例检索定性对比](./figures/Fig06_Relation_Guided_Qualitative_Comparison.png)

**图6 空间关系引导实例检索定性对比。** 四行依次为Q001、Q003、Q024、Q019，五列为SAM辅助参考、LangSplat、THGS、ReLaGS和本文方法，均保留完整评价视角。查询带以红色目标、蓝色关系谓词和青色参照表示三元组。绿色为参考掩膜、红色为预测、青色粗框为匹配参照；Ours保留实际投影位置的设备ID。Q019中O11†虚线框仅表示粗空间位置，预测仍为空、IoU为0。全部IoU沿用原完整视角数值。

**Fig. 6 Qualitative comparison of spatial relation-guided instance retrieval.** Rows show Q001, Q003, Q024 and Q019; columns show the SAM-assisted reference, LangSplat, THGS, ReLaGS and Ours, retaining every full evaluation frame. Query bands encode target, spatial relation and anchor in red, blue and cyan. Green denotes reference masks, red predictions, and cyan boxes matched anchors. Ours retains equipment IDs at their actual projected locations. The dashed O11† box in Q019 indicates only its coarse location; the prediction remains empty with zero IoU. All IoUs are unchanged full-view values.

不同空间关系的分项结果见表2。本文在五种关系的有效查询组中均取得较高的投影IoU，其中前方及邻近关系分别达到70.57%和69.94%。后方关系的平均IoU为49.14%，与该组包含精细实例不可用的蓝色箱组查询等情况有关。各关系组有效样本数量不同，表2用于比较当前查询集合中的实际表现。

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

补充图S1进一步展示各方法在23条有效查询中的IoU分布。本文方法的中位数为66.25%，第一、第三四分位数分别为54.14%和77.96%，19条查询的IoU达到或超过50%，而LangSplat、THGS和ReLaGS分别为5、2和0条。本文在21条查询中取得严格高于全部外部方法的IoU，说明整体表现并非由少数高分结果所主导。同时，Q010和Q019的低分结果仍保留在分布中，反映部分复杂设备实例表达的局限。为分析整体性能背后各机制的具体作用，下文在相同设备先验及评价条件下进一步开展对照分析。


### 4.3 空间关系约束的实例筛选作用

**（1）关键机制消融。** 为区分设备先验之外的两个主要机制对检索结果的作用，在相同场景、设备先验及评价条件下设置无关系约束（w/o Relation）和同可用性粗候选（Box-based）两种配置。前者保留设备精细实例与类别匹配，取消式(8)中的关系筛选；后者保留与完整方法相同的设备匹配及可用性条件，将精细高斯成员替换为式(2)的粗候选。此外，采用允许全部33个设备返回粗候选的配置，分析实际可用性限制的影响。表3给出了相关结果。

**表3 精细实例表达与空间关系约束的机制对照**

**Table 3 Comparison of refined instance representation and spatial relation constraints**

| 配置 | 精细实例 | 关系约束 | 可用性条件 | 投影mIoU/% ↑ | Precision/% ↑ | Recall/% ↑ |
|:--|:--:|:--:|:--|--:|--:|--:|
| w/o Relation | ✓ | — | 精细实例可用性 | 46.52 | 59.18 | 70.54 |
| Box-based | — | ✓ | 同Ours | 62.95 | 70.33 | **83.72** |
| Ours | ✓ | ✓ | 精细实例可用性 | **63.70** | **84.33** | 70.21 |
| 补充：Box-based (all 33) | — | ✓ | 全部粗框 | 68.07 | 72.51 | 90.94 |

注：前三项为主机制对照，Box-based与Ours匹配及返回的设备身份相同，仅高斯成员不同；最后一项同时改变实例表达方式和可用性范围，单独作为补充对照。粗体表示前三项中的最佳指标。评价集合与表1相同。

在保持设备精细实例和类别匹配条件不变的情况下，引入空间关系约束使投影mIoU从46.52%提高至63.70%，Precision从59.18%提高至84.33%，Recall仅降低0.33个百分点。图7(a)的逐查询IoU差值显示，23条有效查询中20条取得改善，2条保持不变，1条下降，其中Q006、Q007及Q024分别提高53.07、50.04及45.65个百分点。这表明关系约束的主要作用是排除不符合空间条件的同类设备，同时保持目标参考区域的覆盖。图7(b)给出的精细实例贡献具有不同的变化规律，将在第4.4节进一步分析。

<!-- FIGURE_INSERT: 最终图7；文件：./figures/Fig07_Relation_and_Entity_Mechanism_Contribution.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图7 空间关系与精细实例的机制贡献](./figures/Fig07_Relation_and_Entity_Mechanism_Contribution.png)

**图7 空间关系与精细实例的机制贡献。** (a) 空间关系约束的逐查询IoU贡献，即Ours相对w/o Relation的差值；(b) 精细实例表达的贡献，即Ours相对同可用性Box-based的差值。两图保持相同23条查询顺序、五种关系分组及纵轴范围，蓝色、橙色、空心圆分别表示正、负、零变化，虚线为平均差值。空间关系约束平均提升17.18个百分点，20条查询改善、1条下降、2条不变；精细实例平均提升0.75个百分点，12条改善、10条下降、1条不变。

**Fig. 7 Contributions of spatial relation constraints and fine-instance representation.** (a) Query-wise IoU contribution of spatial relations, Ours minus w/o Relation; (b) contribution of fine-instance representation, Ours minus availability-matched Box-based. Both panels retain the same 23-query order, five relation groups and vertical range. Blue, orange and open circles indicate positive, negative and zero changes; dashed lines show mean differences. Relations yield a mean gain of 17.18 percentage points: 20 queries improve, one declines and two remain unchanged. Fine-instance representation yields a mean gain of 0.75 percentage points: 12 improve, ten decline and one remains unchanged.

**（2）关系约束下的实例筛选过程。** 以“多层料架右侧的物料车”（Q006）为例，类别匹配获得6个物料车及9个参照料架节点。按式(6)在统一工业坐标系中判定右侧关系，仅物料车O07满足查询条件。图5(a)展示仅基于类别的实例检索结果，图5(b)给出同类设备及参照节点的实际空间布局，图5(c)展示空间筛选后的高斯集合投影。在相同评价视角frame_000321中，无关系约束配置的IoU为42.6%，加入关系条件后提高至96.0%。根据逐视角掩膜统计，两种配置对参考区域的交集均为29 471个像素，漏选像素均为719个，而参考外响应由38 965个像素减少至505个。由于该对照的高斯实例成员保持不变，差异直接体现了同类候选筛选对检索区域的作用。


**（3）不同关系条件下的目标集合变化。** 为说明设备检索不仅能够减少候选数量，还能够随关系描述确定不同实例，进一步比较具有相同目标类别的Q006、Q013和Q024。三条查询的物料车候选集合均为O07、O27、O29、O30、O32及O33。当参照条件分别为多层料架右侧、分隔式料架前方和工作台附近时，匹配结果分别为O07、O27以及O30和O32。为进一步解释候选满足或不满足关系的原因，根据式(6)和式(7)计算各候选相对于判定边界的几何余量：对于右侧和前方关系，分别取$\max_{j\in C_o}(l_i^x-u_j^x-\varepsilon)$与$\max_{j\in C_o}(l_i^y-u_j^y-\varepsilon)$；对于邻近关系，取$\max_{j\in C_o}(\delta-d_{ij})$。余量为正表示至少存在一个参照满足关系条件，余量不为正则表示该候选不满足查询。该余量由冻结的设备空间范围计算，用于解释已有筛选结果，并非新增关系评分机制。补充图S2给出了三个查询的6个候选余量与实际返回结果，计算所得正值集合与原查询记录一致。三条查询的平均投影IoU分别为96.27%、92.28%和76.00%，对应目标集合汇总于表4。上述结果说明，固定的目标类别及设备高斯表达能够服务于不同关系描述，目标身份的选择由参照对象及空间约束共同决定，且允许多目标集合返回。

**表4 同类设备在不同关系条件下的目标集合**

**Table 4 Target sets for the same equipment category under different relational conditions**

| Query | 目标类别 | 关系及参照 | 返回目标 | 平均IoU/% |
| --- | --- | --- | --- | ---: |
| Q006 | 物料车 | 多层料架右侧 | O07 | 96.27 |
| Q013 | 物料车 | 分隔式料架前方 | O27 | 92.28 |
| Q024 | 物料车 | 工作台附近 | O30、O32 | 76.00 |

对全部25条查询进行候选规模统计，类别匹配累计得到108次设备候选，关系约束后得到39次匹配目标，其中17条查询匹配唯一目标，8条保留多个目标。39次匹配中35次具有可用精细实例，其余4次涉及2台设备。这一统计反映设计查询集合中的筛选规模及实例可用性，与区域精度评价相互补充。由于查询本身针对具有关系区分作用的设备组合进行设计，候选数量减少不作为独立的关系正确率指标。

### 4.4 工业设备高斯实例表达分析

在设备层确定关系匹配目标后，最终检索区域由其关联的实际高斯成员决定。为分析粗空间候选与精细实例之间的差异，补充图S3展示多层料架O09的实际提取中间结果。该设备采用两个真实训练参考视角，共14个有效提示点，结合设备尺度及候选约束获取亲和度响应。料架的粗候选包含99 089个高斯，阈值筛选后保留77 804个，经过与相邻实例的冲突分配后得到71 325个最终高斯成员。补充图S3中主要架体获得较集中的亲和响应，精细实例保留了较多架体结构，并减少了部分周围模糊基元；未保留集合中同时可见部分杆件与漂浮结构。该过程体现粗范围内高斯成员的进一步选择，而成员数量的减少本身并不意味着分割精度提高。


表3中，在设备身份、关系筛选和可用性条件相同的情况下，采用精细高斯成员使Precision由70.33%提高至84.33%，Recall由83.72%下降至70.21%，投影mIoU由62.95%提高至63.70%。图7(b)进一步表明，精细实例在12条有效查询中获得IoU改善，10条下降，1条保持不变。为解释这一权衡，依据已有逐视角掩膜统计分析参考外响应（FP）及参考区域漏选（FN）。以每个视角的参考掩膜像素数为分母，沿用式(12)的先视角后查询等权平均方式，同可用性粗候选的平均$\mathrm{FP}/|R|$为34.95%，精细实例为10.23%；对应的平均$\mathrm{FN}/|R|$由16.28%提高至29.79%。这些变化表明亲和筛选减少了粗候选中的非参考区域响应，同时可能损失部分目标参考结构。作为对照，空间关系筛选使无关系配置的平均$\mathrm{FP}/|R|$由70.67%下降至10.23%，而平均$\mathrm{FN}/|R|$仅由29.46%变为29.79%，与第4.3节的机制分析一致。此处$\mathrm{FP}/|R|$表示相对于参考区域面积的额外响应量，并非以背景面积为分母的假正率。

图8进一步将两种具有代表性的精细实例变化进行局部对照。对于蓝色箱组右侧的多层料架查询（Q007），粗候选在展示视角中包含相邻箱体及其他结构，参考外响应为13 188个像素；精细提取后降至337个像素，IoU由38.6%提高至76.3%，但参考漏选也由963个像素增加至2 072个。对于蓝色箱组前方的装配夹具台查询（Q011），精细提取减少了部分非目标响应，但同时未充分保留上部夹具等结构，其参考漏选由1 875个像素增加至11 857个，IoU由71.7%下降至48.4%。两条查询说明精细高斯实例表达对最终区域的影响取决于粗框污染程度、设备结构及亲和选择结果。

<!-- FIGURE_INSERT: 最终图8；文件：./figures/Fig08_Entity_Representation_Effect_on_Retrieval.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图8 设备级高斯实例表达对关系检索区域的影响](./figures/Fig08_Entity_Representation_Effect_on_Retrieval.png)

**图8 设备级高斯实例表达对关系检索区域的影响。** 在匹配设备身份、空间关系及实例可用性条件一致时，对比同可用性粗候选与精细高斯成员的实际检索区域。上行为Q007（frame_000185），展示排除背景及邻近结构的收益；下行为Q011（frame_000177），保留目标结构漏选的损失。依次为SAM辅助参考、粗候选和精细实例。绿色为TP、橙色为FP、紫色为FN；两行分别使用既有共同ROI，包含参考及两种预测的全部前景，左侧全景保留ROI位置。IoU采用完整评价视角数值。该图分析关系匹配身份向高斯区域映射的表达质量，不作为独立实例分割评价。

**Fig. 8 Effect of device-level Gaussian instance representation on relational retrieval regions.** Availability-matched coarse candidates and refined Gaussian members are compared while matched identities, spatial relations and instance availability remain fixed. Q007 (frame_000185, top) shows gains from excluding background and neighboring structures; Q011 (frame_000177, bottom) retains losses of target structure. Columns show the SAM-assisted reference, coarse candidates and refined instances. Green denotes TP, orange FP and purple FN. Each row retains its existing shared ROI containing all reference and both prediction foreground pixels, with a full-frame locator at left. IoUs are full-view values. This analyzes the mapping from matched identities to Gaussian regions, not a separate instance segmentation evaluation.

进一步考虑实例可用性的实际影响，允许全部33个设备粗候选参与返回时，投影mIoU和Recall分别达到68.07%和90.94%，高于完整方法，Precision为72.51%。这说明直接使用设备粗先验具有较强的区域覆盖能力，尤其能够返回部分精细实例不可用的目标。精细实例表达的价值主要体现为降低参考外区域响应及建立可独立访问的高斯成员，而非在所有指标上超越粗框。因此，在需要较高区域纯净度的关系检索场景中，亲和筛选具有相应作用；其结构保留能力仍受原始重建、提示覆盖及局部特征差异制约。

### 4.5 三维实例输出及计算效率

关系引导检索的目标是实际三维高斯成员而非单幅图像中的响应区域。图9以Q006为例，在执行一次关系查询获得目标设备O07的固定高斯集合后，分别从斜视和侧视方向进行完整场景投影及独立实例渲染。两个方向对应同一高斯成员集合，无需重新分割或重新确定目标身份。这一结果展示了设备层关系筛选与高斯层实例表达之间的对应，能够在不同观察位置下访问所检索设备的已重建结构。最近设备查询及局部重建设备也可以通过相同的身份关联机制返回相应状态和可用高斯区域。

<!-- FIGURE_INSERT: 最终图9；文件：./figures/Fig09_Multiview_Relational_Retrieval.png；原图来源、编号对应及绘图资料见 ./figure_mapping.md。 -->
![图9 关系检索结果的多视角三维表达](./figures/Fig09_Multiview_Relational_Retrieval.png)

**图9 关系检索结果的多视角三维表达。** Q006仅执行一次关系查询，返回O07的同一组27,176个冻结高斯。两列为斜视和侧视：上行展示原完整场景中的目标红色高亮，并仅对实际匹配且可见的参照作青色标记；O28†以虚线粗范围表示其参照身份，不充当可用精细实例。下行为对应相机下的独立O07实例，裁剪空白并放大以便观察结构，不与上行作像素尺度对齐。两个方向共享完全相同的成员索引，不重新分割或查询，也不作为新的跨视角准确率实验。

**Fig. 9 Multi-view 3D representation of a relational retrieval result.** Q006 executes one relational query and returns the same frozen set of 27,176 O07 Gaussians. Columns show oblique and side views. The top row highlights O07 in red within the original full scene and marks only actual matched anchors where visible in cyan. O28† uses a dashed coarse extent to indicate its anchor identity, not an available fine instance. The bottom row shows isolated O07 under the corresponding cameras, with blank space cropped and the instance enlarged for structural inspection rather than pixel-scale alignment. Both directions share identical memberships without repeated segmentation or queries; this is not a new cross-view accuracy experiment.

表5比较各方法实际在线查询及输出两个固定评价视角的计算耗时。采用同一RTX A6000 GPU，每条查询预热1次，进行3次CUDA同步测量，取中位数后对25条查询平均，不含模型加载及文件导出。本文的在线查询和端到端计算耗时分别为2.58 ms和20.07 ms。离线建立设备成员及关系后，在线查询可通过类别匹配、关系约束及索引访问获取目标集合，减少查询时重复执行实例提取的计算。本文主查询命中已知类别别名，LangSplat的查询阶段包含文本编码、像素特征解码及后处理，故端到端耗时更适合描述本次实际输出协议下的计算差异。

**表5 各方法的在线检索效率**

**Table 5 Online retrieval efficiency of the compared methods**

| 方法 | 在线查询/ms ↓ | 两视角渲染/ms ↓ | 端到端计算/ms ↓ |
|:--|--:|--:|--:|
| LangSplat | 346.61 | 53.79 | 406.72 |
| THGS | 10.73 | 44.89 | 55.57 |
| ReLaGS | 106.59 | 21.30 | 127.79 |
| Ours | **2.58** | **17.45** | **20.07** |

注：25条查询各输出2个938×528视角；各阶段及端到端时间独立测量，后者不由前两列相加得到；不含离线构建、加载和导出耗时。

本文共享亲和特征的一次性训练耗时为1 852.45 s（约30.87 min）。初始设备提取后复用同一特征检查点处理其余设备，完成全部33个设备的实例构建而未增加亲和训练，其中9个既有可用实例的高斯成员保持不变。这说明离线亲和特征可在同一场景的不同设备实例表达中共享。原始场景重建和人工粗先验准备具有额外成本，其他方法的历史离线阶段记录不完整，故本文重点比较在线检索成本。

### 4.6 讨论与局限性

当前实验从设备关系约束和高斯成员表达两个层面验证了方法作用。在相同实例条件下，空间关系能够减少错误同类设备的区域响应；设备身份与精细高斯成员的关联使检索结果能够直接作为三维区域访问。相对于粗候选，精细选择体现为参考外响应减少与目标结构保留之间的权衡。两种机制分别对应目标设备确定和实际三维区域表达，共同形成关系描述到高斯实例的映射。

本文适用于具有已知设备身份、类别及粗空间范围的工业场景，空间关系依赖统一方向和预设几何阈值，尚未验证先验误差、跨场景布局变化及未知设备条件下的表现。原始重建缺失、复杂遮挡及跨材质结构可能影响高斯成员提取，当前实例可用性来自离线视觉检查。整体对比包含不同方法的先验和基础场景表示差异；评价基于单个工业车间、设计查询及SAM辅助参考，目标身份与本文共享M0先验，部分困难参考未纳入统计，部分查询还共享设备与相机。因此，现有结果表征当前先验条件下的投影检索表现，不等同于独立三维真值精度或跨场景泛化能力。

## 5 结束语

针对工业场景中同类设备语义歧义以及粗空间范围难以直接表达独立高斯实例的问题，本文提出工业先验引导的空间关系三维实例检索方法。通过设备级粗空间约束、多视角提示及共享亲和特征建立设备身份与高斯成员的关联，依据统一工业坐标及粗空间属性进行关系判定，并将关系匹配设备映射为实际高斯集合。在真实工业车间中，所提方法在23条有效查询的SAM辅助投影评价下获得63.70%的mIoU和84.33%的Precision；同先验、同实例条件下的空间关系约束使mIoU提高17.18个百分点。精细实例表达能够降低非目标区域响应，但存在结构保留损失。本文为已有工业场景信息与三维高斯实例之间的关系引导访问提供了一种实现途径。后续将结合独立实例标注及更丰富的工业场景，进一步研究空间先验误差和复杂设备结构对检索结果的影响。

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

补充图S1—S3分别提供逐查询IoU分布、关系判定余量与O09提取过程，原有实验数据及图像内容保持不变。

### 补充图S1

![图S1 各方法的逐查询IoU分布](./figures/FigS01_Query_Performance_Distribution.png)

**图S1 各方法的逐查询IoU分布。** 每种方法包含全部23条有效查询，散点表示单条查询的平均投影IoU，箱体为第一至第三四分位数，中线为中位数，菱形为均值，须线为1.5倍四分位距内的实际极值。散点仅在横向作显示抖动。

**Fig. S1 Query-wise distribution of projection IoU.** All 23 evaluated queries are shown for each method. Boxes span the first to third quartiles, center lines indicate medians, diamonds indicate means, and whiskers extend to observations within 1.5 IQR. Points are jittered horizontally only.

### 补充图S2

![图S2 同类别设备在不同关系条件下的判定余量与目标集合](./figures/FigS02_Query_Conditioned_Target_Sets.png)

**图S2 同类别设备在不同关系条件下的判定余量与目标集合。** (a) Q006，多层料架右侧的物料车，返回O07；(b) Q013，分隔式料架前方的物料车，返回O27；(c) Q024，工作台附近的物料车，返回O30与O32。各图采用相同6个物料车候选及其身份顺序。红色表示正余量及实际匹配目标，灰色表示不满足关系的候选，虚线为零判定边界。余量采用SfM相对单位，反映各自几何判定条件，不作为不同关系之间的统一置信度。

**Fig. S2 Relation decision margins and query-conditioned target sets within the same equipment category.** (a) Q006: carts to the right of multi-tier racks, returning O07; (b) Q013: carts in front of compartmented racks, returning O27; (c) Q024: carts near workbenches, returning O30 and O32. All panels share the same six cart identities and order. Red indicates positive margins and selected targets, gray denotes rejected candidates, and the dashed line indicates the zero decision boundary. Margins are in relative SfM units and are not cross-relation confidence scores.

### 补充图S3

![图S3 工业设备高斯实例的实际提取过程](./figures/FigS03_Equipment_Instance_Extraction.png)

**图S3 工业设备高斯实例的实际提取过程。** 以多层料架O09为例：(a)(b) 两个真实训练参考视角（frame_000295、frame_000296），绿色为提示掩膜，黄色点为实际使用的正提示；(c) 粗候选高斯；(d) 尺度门控亲和度响应；(e) 最终精细实例；(f) 未保留高斯集合。(c)—(f)采用相同斜视相机及裁剪范围，亲和度统一色标为0～1，阈值为0.85。最终成员变化包含冲突分配的影响，未保留集合不等同于背景真值。

**Fig. S3 Actual extraction of an equipment Gaussian instance.** Multi-tier rack O09: (a,b) two real training reference views with prompt masks in green and accepted positive points in yellow; (c) coarse candidates; (d) gated affinity response; (e) final refined instance; (f) excluded Gaussian subset. Panels (c–f) use the same oblique camera and crop. Affinities use a 0–1 color scale with threshold 0.85. Exclusions include inter-instance conflict assignment and are not background ground truth.
