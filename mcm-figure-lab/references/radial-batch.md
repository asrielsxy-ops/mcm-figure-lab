# 雷达图、饼图与环图专项

六张新原图均来自已核实的 O 奖论文。每行占一个训练名额；忠实重绘、改进版、同图中的子面板分别留存。下列 R/P/D 编号仅在本专项使用。

| 原图与作图代码 | 核对什么 | 数据及几何依据 |
| --- | --- | --- |
| [R01 · 叠加雷达](../examples/radial/b1/R01/draw.py) · [2330760 队图 7](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/Z/2330760.pdf#page=14) | 五项奥运影响指标的两级分界在哪里？哪个指标的两道分界相距最远？ | 十个印刷数来自第 14 页表 7，并与同页图 7 的十处标签核对。忠实版半径按原 PDF 五段路径在各轴上的投影恢复。OFI 顶点折算约为 0.33、0.66，与表文不符；改进版采用表值。 |
| [R02 · 左右并排雷达](../examples/radial/b1/R02/draw.py) · [2308000 队图 4](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/E/2308000.pdf#page=9) | 两个光污染子系统各由哪些指标主导？哪些维度权重最低？ | 第 9 页图 4 两面板共十项权重均从原图文本层逐项抄录至三位小数。权重是模型投影系数，原式为平方和归一，不是总和为一的份额。 |
| [P01 · 单幅普通饼](../examples/radial/b1/P01/draw.py) · [2207864 队图 3](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/B/2207864.pdf#page=5) | 五州日用水量分别占五州合计的多少？哪个州超过一半？ | 同页表 2 抄录五州各三部门日用水量。每州三项之和除以五州十五项合计，使用未舍入份额画角度；图 3 的标签是四舍五入的整数。 |
| [P02 · 同题并排饼](../examples/radial/b1/P02/draw.py) · [2310767 队图 15](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2310767.pdf#page=20) | 三个预测难度等级内，单词中不同字母个数的组成怎样变化？ | 图 15 的三组图例与整数百分数逐项抄录。每幅单独以本难度组为 100%；原文未公布三组样本量。忠实版按像素测得的角宽绘制，改进版按公布百分数绘制。 |
| [D01 · 并排单层环](../examples/radial/b1/D01/draw.py) · [2218144 队图 7](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/E/2218144.pdf#page=17) | 碳汇、经济价值和生态保护三个维度内，哪个指标的权重最大，各占多少？ | 照录图 7 的 12 个扇区标值与图例。每圈使用本维度四项权重作分母。邻近文字给出 EV 末项 0.26、EP 首项 0.13，图面分别标为 FL 28%、AAW 31%；本次按图中值保留各组闭合，不将邻文修成同一口径。 |
| [D02 · 父子分层环](../examples/radial/b1/D02/draw.py) · [2200084 队图 8](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/B/2200084.pdf#page=11) | 五个州如何分担水电用量？各州内部的住宅、农业和工业又如何分配？ | 五个州在五州总水电用量中的份额由图8内层角度估读。各州内部住宅、农业、工业三个份额逐项转录原图，均合计 100%。外层子扇区角度按所在州的角宽乘该州内的印刷份额构造。 |

[选型与几何绘制](radar-pie.md) · [无图名小问及作答记录](../examples/radial/b1/transfer/result.json)

每幅原图、数据指纹、校准值及归档页码均可在对应目录的 meta.json 回查。安装 matplotlib、numpy、pymupdf 后，在单个案例目录运行 `python draw.py` 可重建 faithful.pdf、variant.pdf。字体对齐优先使用本机可用的原稿相近字体，不同机器的字体回退可能改变字形。

另有六道自拟小问在单独会话中实画，用于诊断图型选择及不适用的情形。预设要考的读图任务、实际选择及数据分别留存。另行封存的两道正式盲测已揭图，详见[选型、读数及适用范围](radial-blind.md)。两题单列为评测，训练原图累计 55 张。
