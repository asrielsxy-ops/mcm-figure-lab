# 优化图第二组

本组六张训练图使用 T13–T18。页码为 PDF 页。先根据匿名小问选择图型，再与原稿对照。脚本默认从本题目录的作图数据生成 faithful.pdf 和 variant.pdf。

| 图号 | 原稿页 | 题目要读的量 | 改进版的取舍 |
| --- | --- | --- | --- |
| [T13](../examples/optimization/b3/T13/draw.py) | [2022 B · 2211922 · O 奖 · 图 10](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/B/2211922.pdf#page=15) | 五个州按优化方案获得发电用水和一般用水。已有各州按用途分配的水量，均使用同一数量单位。请使读者可以逐州对照两种用途，找出用水规模最大的州，以及一般用水超过发电用水最多的州。 | 保留五州顺序和并列柱，在新墨西哥州的一对柱旁用短括号标明差额；轴标写明单位，省去原图的通用标题。 |
| [T14](../examples/optimization/b3/T14/draw.py) | [2022 E · 2223269 · O 奖 · 图 9](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/E/2223269.pdf#page=21) | 一套百年森林经营方案分五个连续二十年阶段。已知各阶段的固碳、水源涵养、土壤保持三项增量（吨），以及木材产量（立方米）。请让读者判断哪一时期三项生态指标同时最高、该期的木材产量处在什么位置，并可读出其他各期的指标走势。 | 定稿沿用原图的三组柱与折线，共享五个时期。原图首期印为 2010–2040，表 10 为 2021–2040；该差异保存在图外。 |
| [T15](../examples/optimization/b3/T15/draw.py) | [2022 A · 2216547 · O 奖 · 图 12](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/A/2216547.pdf#page=17) | 在同一场约21公里的计时赛中，模型分别为男性和女性计时赛专家、男性和女性冲刺手给出各里程的建议输出功率（W）。请让读者能比较同一性别的两类选手在起步后头3公里的配速差别，并能追踪四类选手在后续赛段的输出。原始优化器输出未公开，提供的是按里程估读的数据。 | 总体按性别左右并排，每幅只放两条，便于对照同一性别的冲刺手和计时赛专家。两幅统一距离、功率标尺；轴注明公里与瓦特，颜色对应原稿。 |
| [T16](../examples/optimization/b3/T16/draw.py) | [2025 B · 2524607 · F 奖 · 图 4](https://raw.githubusercontent.com/Heath000/COMAP-2025-B-Fanalist/main/2524607.pdf#page=13) | 哪项政策组合在早期和末年领先？16 个候选之间的差异如何变化？ | 十六个平级方案在同一时间轴比较领先和换位。定稿用一个框画全，保留四位编号并整理端点标签。 |
| [T17](../examples/optimization/b3/T17/draw.py) | [2022 C · 2208834 · O 奖 · 图 12](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/C/2208834.pdf#page=16) | 在图示已试回看天数中，哪一个窗口的期末账户价值最高，邻近候选差多少？ | 保留橙线与浅橙底，补齐细黑图框，以一个空心圈和短标签指出峰点；相邻候选用小实点标出。 |
| [T18](../examples/optimization/b3/T18/draw.py) | [2023 B · 2307381 · F 奖 · 图 14](https://raw.githubusercontent.com/QiLong25/MCM2023-Problem-B-Finalist/main/2307381.pdf#page=20) | 分别从农业、畜牧业和旅游业看，哪个分区配置给该行业的土地比例最高？ | 沿用三个等角玫瑰图、分区颜色和次序，以同一百分比半径标定三幅，只在各行业的最大扇区旁直接标出分区与数值。 |

[六题的独立选图、理由与备选](../examples/optimization/b3/choices.json)

## 从本组带到新题的经验

- 给定一套最优分配后，先确定比较方向。T13 要看同一州的两种用途，把两项并排放在共同零点上；T18 要按行业挑出占比最高的分区，三幅图采用相同的百分比标尺，颜色始终对应同一分区。在不同地区之间比较占比时保留各自的分母。
- T16 的十六条轨迹比较同一指标，读者要在所有方案中识别领跑者和首次年度换位。共轴后检查原刻度、端点和系列编号。T15 则按小问要求在同一性别内比较两类车手，左右并列两幅更便于跟踪。
- T14 已用原图的柱线组合说明五期产出的对应关系，忠实版就是定稿。T17 在整数候选上保留峰值及相邻候选，估读精度随原图分辨率。

## 揭图后修订

| 图号 | 用户复核与采用的版本 |
| --- | --- |
| T14 | 四幅分图削弱了同一时期的柱线对应。运行[训练脚本](../examples/optimization/b3/T14/draw.py)即可重建忠实定稿。 |
| T16 | 十六组是平级候选；[同框定稿](../examples/optimization/b3/T16/feedback/draw.py)保留全部 320 个年度点、十六个方案编号及领先换位。 |
| H05 | 首答采用两幅折线，用户判定选图失败。按同一候选对齐惯性柱与轮廓系数线，是本题的[柱线迁移示例](../examples/evaluation/optimization-03/H05/feedback/draw.py)。作者最终取 3 类；按图上印刷数据，4 类轮廓系数最高（0.43），随后惯性降幅由 59 收窄至 26。[论文图 6](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/F/2513705.pdf#page=10) |
| H06 | 用户认可三阶段桑基图。第二次修订由赛事决定全程颜色，五个市场发往同一场的支流与终点使用同一颜色。节点只保留名称、容量与关键份额。[全路径按赛事着色](../examples/evaluation/optimization-03/H06/feedback/draw.py) · [论文图 10](https://raw.githubusercontent.com/Hotpot83/MCM-2025-2026/0c8106d3c5b84b833b249678cfda2f507a9bc2f0/D%20-%20Managing%20Sports%20for%20Success/2610917.pdf#page=18) |

T13、T15、T17、T18 随本组其余训练总体获认可。H05 与 H06 的首次技术评阅均为 8/8，上表另记用户对选图与风格的判断。两份盲测修订从各题目录运行 `python feedback/draw.py --input input --output review.pdf`。本轮仍计 82 张完整训练原图。
