# 数据来源与精度专项

运行每个案例的 `python draw.py 输入目录 输出目录` 生成忠实版和改进版。各目录保存中性题面、作图数据、证据记录、来源及精度说明。

| 编号 | 题目与论文原页 | 精度判断 |
| --- | --- | --- |
| [T01](T01/draw.py) | Wordle 七类结果各占多少，哪一类最常见？ [2023 C · 2309397 · 图 11](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2309397.pdf#page=13) | 当原图已直接标数，逐项照录位数。柱长与标签的细微差异分别留存。整数百分数不能反推出人数或精确成功概率。 |
| [T02](T02/draw.py) | 同一个字母出现时，分别有多大比例落在五个词位？ [2023 C · 2310767 · 图 19](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2310767.pdf#page=22) | 同图若同时有柱高读数与可复算的底表，分别绘制。保留筛选口径、分母和边界校准。样本范围有分歧就保留差异，避免用表值覆盖原图。 |
| [T03](T03/draw.py) | 经济、社会和生态三项光污染风险权重分别是多少？ [2023 E · 2314817 · 图 8](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/E/2314817.pdf#page=11) | 独立留存图上标值、正文权重和实际进入模型的数表。重算沿用作者给出的矩阵及归一方式，结果精度和分母可复核。 |
| [T04](T04/draw.py) | 十二项单词特征与难度是什么方向的关系？哪两项分别给出最大的正值与负值？ [2023 C · 2318036 · 图 10](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2318036.pdf#page=19) | 可选中 PDF 矢量柱不代表取得了系数底表。用印刷刻度换算，输出小数位应反映图面分辨能力。 |
| [T05](T05/draw.py) | 有、无夜间人工照明时，树木展叶日期随温度怎样变化？在图示温度约 61 时相差多少天？ [2023 E · 2314817 · 图 5](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/E/2314817.pdf#page=8) | 只记录确实可见的标记。两个情景的温度范围不同，各自止于最后一个标记。由估读点求差，差值继续使用近似精度。 |
| [T06](T06/draw.py) | 三种效用情景下，采用新指标的收益怎样随时间与成本变化？图中和正文的参数值如何取舍？ [2022 D · 2218897 · 图 10](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/D/2218897.pdf#page=21) | 图例、正文和曲线各自登记出处。公式存在时仍需核对初值与参数。初值只能从图上反推时，把收益保留为图读值。 |
