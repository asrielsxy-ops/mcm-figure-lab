# 优化图专项 · 第一组

六张获奖论文原图对应六个训练名额，累计 67 张。每题的独立选图来自仅获得小问、数据和上一版绘图指令的单独会话。忠实版和改进版均依据论文原图。

| 题号 | 原图定位 | 独立主选 | 读图结论 |
| --- | --- | --- | --- |
| [T01](../examples/optimization/b1/T01/draw.py) | [2022 A · 2200289 · 图 11](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/A/2200289.pdf#page=16) | 单幅迭代折线。横轴为轮数，纵轴为完赛时间（秒）；用青色连线呈现全部100轮，突出第1、20、100轮，并用短标引定位平台起点。 | 第 1、20、100 轮约为 6,150、4,830、4,330 秒。约第 40 轮后，图上的用时变化已很难辨认。 |
| [T02](../examples/optimization/b1/T02/draw.py) | [2022 A · 2207343 · 图 8](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/A/2207343.pdf#page=11) | 时间—目标功率的阶梯图。用实数秒安排每一段的起止边界，以深蓝色水平段的高度编码 W/kg，标出三个转弯及坡段，直线路段使用同一水平。 | A 弯约在 1,970–2,000 秒，目标 2.94 W/kg，低于 D 弯的 3.23 和 C 弯的 4.94 W/kg；相对直线 6.5 W/kg，低约 3.6 W/kg。 |
| [T03](../examples/optimization/b1/T03/draw.py) | [2022 B · 2228168 · 图 8](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/B/2228168.pdf#page=17) | 历代已找到的最佳目标值阶梯图，横轴为代数，纵轴用10¹⁰美元。用紫色阶梯表示更新和保持，标出较早的小幅跃升、最陡的代数段与末端平台。 | 约第 35–50 代上升最明显，后期平台约为 4.61325×10¹⁰ 美元。轨迹表示一次搜索中已找到的最好结果。 |
| [T04](../examples/optimization/b1/T04/draw.py) | [2022 E · 2220714 · 图 6.2](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/E/2220714.pdf#page=18) | 6×4带数值热图。行依采伐百分比排，列依轮伐年数排，连续的绿色深浅表示评价得分，用边框圈出前两名，在两格间的版外余白标差值。 | 在 24 个候选组合中，采伐 40%、轮伐周期 15 年的综合得分最高（91.85）；第二名为 20%、10 年（87.46），相差 4.39 分。 |
| [T05](../examples/optimization/b1/T05/draw.py) | [2025 B · 2502617 · 图 4](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/B/2502617.pdf#page=9) | 上下两幅共用游客规模横轴的折线图。上幅同轴绘收入（青）和成本（橙），下幅以紫线绘给定净收益，设零基线并标两处过零点和离散最高值对应的游客规模段。 | 两处盈亏平衡点约为 0.15 和 1.37 百万人；游客约 0.75 百万时净收益接近峰值，约 160 个图示经济单位。 |
| [T06](../examples/optimization/b1/T06/draw.py) | [2025 B · 2524607 · 图 5](https://raw.githubusercontent.com/Heath000/COMAP-2025-B-Fanalist/main/2524607.pdf#page=14) | 按年份排20根水平百分比堆叠条，基础设施（蓝）贴零基线，其后是环保（绿）与社区（橙）。设50%参考线，直接标出首次过半及2044年的两项其余份额。 | 2032 年基础设施首次超过一半，为 50.1%；2044 年基础设施、保护和社区项目分别为 51.2%、24.1%、24.7%。 |

训练净图可从各题目录运行 `python draw.py` 重建。逐题 meta.json 记录优化目标、来源、数据依据、估读口径及改动；独立选型与初稿源码位于 choices 目录。

[优化图选型指引](optimization.md) · [两道正式盲测](optimization-b1-holdout.md)
