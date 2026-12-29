# 美赛科研绘图 Skill

这个项目保存了 Codex 绘图指令、逐篇文献索引、逐图记录、复现代码和测评材料。原有训练覆盖 43 张独立参考图，含前期 5 张、首批 24 张和预测专项 14 张。随后在三道整题、六个阅读任务上进行了选图盲测。揭图后有五张依用户反馈修订，单列为版式案例。各批预测图见[预测图索引](references/forecast.md)，五张修订图的重绘代码、用数口径及版式练习见[版式反馈案例](examples/layout-feedback/README.md)。

首批 24 张含 21 张 O 奖和 3 张 F 奖原图，用户已认可最后一组的六张忠实版。第 23 张沿用忠实版分组柱图，另外五张保留少量关键点提示。另有一个题材设计参考，以及三道新情境下的选图初筛。后者尚无独立人工评分。

## 使用

[成对差额与临界值](references/source-precision.md#差额与临界复核)可用 Python 标准库核对。整篇图组可结合[原量对照和题材符号](references/paper-plan.md#从差距追到来源)保留定量信息，区分实际轨迹、阈值与模型延长。

整篇插图可先按[图表分工](references/paper-plan.md)确定问题、证据与正文的衔接。参考[四篇原稿](references/article-cases.md)的跨图处理，按需使用 `scripts/paper_review.py` 对整套 PDF 核对与试排。原图统计范围不变。

Matplotlib 交付可用[随图核验](references/figure-review.md)。从底表独立绑定数值、核对图例与遮挡，导出后按图号追踪输入和文件变动。附可运行示例。原生 PowerPoint 仍在实际渲染后检查分支与连接。

[选图依据](references/chart-choice.md)覆盖 500 个独立图号、148 篇论文、25 道赛题。136 张已复现，364 张仅作原稿观察。查[任务与结构速查表](references/chart-counts.md)或用 Python 标准库运行 `python scripts/chart_evidence.py --task 类别比较 --structure 同量分组`。用 `--list` 列出可查条件，`--check` 核对[逐图编码](references/chart-cases.csv)、复现台账与速查表。训练和盲测前同时核对已见题与历史评测登记。下文的累计数量按各批次当时的进度记录。

[数据来源与精度专项](references/source-precision.md)收录六张训练图的出处、数值来源、作图表和重绘脚本。

[层级与构成专项](references/hierarchy-choice.md)收录六张训练图。五州用水用主饼和明细饼区分分母，救灾信息在树节点内并列两套权重，生态服务按四个父类连接十一项指标，光污染分区用光源、设施和生物解释三种量。每例均保留原图出处、数据、忠实版和最终稿脚本。[六个可复跑案例](examples/hierarchy/b1/README.md)

[比较图专项第二组](references/comparison-b2.md)新增六张独立训练原图，累计 61 张。每题保留中性题面、揭图前的独立选择、重绘数据与代码。另有两道整题留出已完成[选图盲测](references/comparison-b2-holdout.md)。

这两题的反馈修订提供了可复跑的[饼环直接标数](examples/evaluation/comparison-b2/H01/feedback/draw.py)和[依论文原图绘制分组柱](examples/evaluation/comparison-b2/H02/feedback/draw.py)。从各自的 feedback 目录运行 `python draw.py`，即可用相邻 input 目录中的作图数据重建净图。

[雷达图、饼图与环图专项](references/radial-batch.md)新增六张训练原图，累计 55 张。附[图型选择与绘制规则](references/radar-pie.md)、可复用函数和六道不提示图名的实画诊断。两道整题留出盲测已完成，见[选图与读数结果](references/radial-blind.md)。

港口图 9 的[同心圆雷达复现](examples/radial/port-maturity/README.md)按原稿轴向、笔画和分面编号绘图，在每个圆的一条径向上标出五个刻度。独立选定其他题目的标值密度时，参阅[12 张 O 奖原图的分面统计](references/radar-labels/README.md)。

[比较图专项第一组](references/comparison.md)新增六张训练原图，原有 43 张与本组合计 49 张。第一组获用户整体肯定，已用冻结版完成[两道留出题盲测](references/comparison-blind-02.md)。每张原图的忠实版、改进版与同数据换问使用同一个训练名额。

在 Codex 中指定此目录的 SKILL.md，提供赛题小问和数据，或指定参考论文的队号、页码和图号。网球复现示例位于 `examples/tennis-missingness/`；在该目录安装 Matplotlib 后执行 `python redraw.py`。有官方数据时，可用 `--points 2024_Wimbledon_featured_matches.csv` 从逐分记录重算。脚本默认在本例目录输出 PDF。

公开包可以独立生成网球图、Wordle 同数据选图对照页和自编的三节点 PPT 示例。两张 Wordle 原布局流程图的源码、复现 PPT 与实测记录存放在本地底稿中，按队号和图号归档。

首组六张中五张已经修订，第五张沿用用户认可的首版。第 7–12 张获用户整组认可。第 13–15 张依反馈调整字体后，用户同意进入第 19–24 张。最后一组的每份 `redraw.py` 都从同一套输入生成 `redraw.pdf` 与 `variant.pdf`。可在 [首批 24 张审阅记录](references/batch24.md) 找到逐图的代码、字体证据和审阅状态。项目的长期绘图偏好见 [配色、文字与字体验收](references/figure-style.md)。

复跑预测专项可用 `python -m pip install matplotlib numpy pymupdf pillow scipy fonttools` 安装依赖。在案例目录运行 `python redraw.py`，在批次目录运行 `python check_values.py`。系统字体可用性会影响字形匹配，实际使用的字体及位图取样依据见逐图记录。

## 查资料

| 路径 | 内容 |
| --- | --- |
| references/papers.csv | 2022–2026 年 223 篇论文的队号、主题、奖项、来源与访问条件。包含 2023 春季 Y/Z，F 奖为已核实的子集 |
| references/figures.jsonl | 逐图记录。记录研究问题、图中变量、设计选择、数值依据及改动；纸面页和 PDF 页分别编号 |
| [按任务选版式](references/layout-choice.md)、[原稿判读依据](references/layout-census/codebook.md) | 查找四边框、并排面板、同框曲线、图区底色和区间填色的使用条件；附 43 张训练原图及单列的 6 张已揭图样本的逐图统计 |
| references/method.md | 对照复现、读图近似、选型评价与新题验收口径 |
| references/wordle-comparison.md、references/next-batch.csv | 两组同题对照的选型经验，以及跨三个赛题的 24 张候选图 |
| references/batch24-g4-style-audit.json | 第 19–24 张按系列取色、原有图形及文字保留情况、第 22 张标值间距 |
| scripts/index_figures.py | 对有文本层的论文定位图题；按队号核对所存版本的 SHA-256，并记录缺失文件、稀疏文本页和未匹配到图题的文件 |
| examples/tennis-missingness/ | 可执行的重绘示例，含四项统计与两场比赛的汇总值 |
| examples/wordle-interval-choice/ | 从同一组七档预测分别生成点图和区间图，含读图近似汇总值、单位和出处。可在该目录运行 `python render.py --output comparison.pdf` |
| scripts/render_flow_pptx.py、examples/editable-flow/graph.json | 从外部 JSON 生成节点文字可改、箭头绑定到形状的 PPTX。附自编的三节点汇合示例 |

运行流程图示例可用 `python scripts/render_flow_pptx.py examples/editable-flow/graph.json output.pptx`。在 Python 3.14 环境中用 `python -m pip install -r requirements.txt` 安装三项直接依赖。生成器会重读 PPTX，检查每条有向边是否和输入一致。

批量定位图题需要额外安装 PyMuPDF（本轮使用 1.28.2）。有本地论文库时，可运行 `python scripts/index_figures.py --archive archive_manifest.csv --year 2023 --problem C --output-dir candidates`。清单中的 PDF 路径以清单所在目录为基准；扫描输出适合保存在本地底稿。

作者论文 PDF、原图和官方原始数据包与这个可分享目录分开保存。公开项目保留参考链接、必要的校验信息和独立编写的代码。公开阅读链接本身不代表再分发授权。新增上游材料时，记录适用许可或授权文件，再决定是否随项目发布。COMAP 的使用说明见 [Permissions/Use](https://www.comap.org/permissions-use)。

[优化图专项第一组](references/optimization-b1.md)收录六张训练原图，累计 67 张。[两道按整题留出的盲测及其反馈修正版](references/optimization-b1-holdout.md)保留首次作答与评分，并提供同轴并列柱、鲜橙单曲线和纯黑实线轴框的可复跑例子。

[优化图修订后第一组](references/optimization-b2.md)新增六张训练图，累计 73 张。另见[两道按整题留出的盲测](references/optimization-b2-holdout.md)。

[立体图、局部放大与候选比较](references/spatial-detail.md)新增三张完整的论文原图复现，累计 76 张。案例包括叠层曲面、分类点云、向量与等值面，以及 H04 透视分层线的反馈重绘。局部放大另收黄金曲线、县域定位和两幅赛道尖尾卡片。H03 的两种修订都保留六个候选的三项金额。文末附新数据迁移练习、读图任务和核验记录。

[立体图与局部放大图四题盲测](references/spatial-detail-holdout-01.md)包含四份独立题目、首次选型、作图及揭图后的比较。[用户反馈与修订](references/spatial-detail-holdout-01.md#用户反馈与修订)提供逐季分层柱阵、带左侧数值色标的曲面、按两种情景各画五条种群曲线的示例，并标明用户认可的 R4 局部放大示例。

[优化图第二组六张训练与选型依据](references/optimization-b3.md)，图号 T13–T18。

本组复核收录 T14 忠实柱线图、T16 十六方案同框、H05 同候选双指标柱线图和 H06 起点到终点的赛事配色。[定稿与反馈修订](references/optimization-b3.md#揭图后修订)

[优化图最后一组六张训练与选型依据](references/optimization-b4.md)，图号 T19–T24。

敏感性分析先确定扰动基准、正负含义和输出尺度；平台、系数组合、分布扰动分别选图。见[敏感性分析的首组六例](references/sensitivity.md)。

[敏感性第二组六张训练与选图记录](references/sensitivity-b2.md)。

[敏感性第三组六张训练与选图记录](references/sensitivity-b3.md)。

流程图按三张训练和一张额外盲测推进。分别识别条件分支、时间步循环、并行证据和无向关联；题材元素用于解释具体任务。见[流程图首组三例与可编辑源图](references/flowcharts-b1.md)。

流程图训练对照使用中文栏名“原图”“重绘”“改进”，图内和其余可见文字统一用英文。独立图页仅保留图形内容。[复评、并行融合与物质循环三例](references/flowcharts-b2.md)。

[流程图第三组与潜水器修订示例](references/flowcharts-b3.md)

[流程图第四组：原图中的题材、模型关系与重绘规范](references/flowcharts-b4.md)。

若模型追踪利益或物资的去向，把能识别的受益者或受益环境直接画在箭头终点。分别检验每条边的来源、传递的东西和接收对象。在图上只保留区分这些关系所需的短标签。两个机制作用于同一生态系统时可共用一个场景，用箭头落点和线型区分拨款与预期影响。抽象状态难以辨认时仍可保留命名节点。 见[第五组流程图与受益端点示例](references/flowcharts-b5.md)。

读者需要判断哪些位置发生变化时，把同一对象的几个状态按时间并排，固定网格的尺度、方向、行列和对象位置，共用图例。用轻量标记追踪受干预地块，也抽查一块未受干预的地。保留的树可以在原位长大。没有逐位置对应依据时，选择有数据支持的过程表达。 见[第六组流程图与林地网格示例](references/flowcharts-b6.md)。
