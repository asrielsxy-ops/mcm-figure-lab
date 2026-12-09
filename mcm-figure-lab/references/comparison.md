# 比较专项 · 第一组

本组新增六张训练原图，分属三篇 O 奖论文。每张原图计一次。第一组获用户整体肯定，额外两张整题留出盲测已经完成。[盲测记录](comparison-blind-02.md)。盲测、反馈重画及同数据换问分别登记。

比较任务也会出现在优化题中。例如预算决定哪一个方案获选，读者还要对照落选对象的投入、收入与利润。选图时先列出每个对象需要读出的字段；再检查给未入选对象换一行，仍能从图上读出收入与利润。金额比较用共同单位和零点，获选方案单独标记。[H03 原图格式与共尺度修订](spatial-detail.md)

| 序号 | 读者任务 | 论文原页 | 原稿和取数 |
| --- | --- | --- | --- |
| [C01](../examples/comparison/b1/C01/draw.py) | 七项特征中，三轮的最高分各属于谁，哪项的轮间差异最大？ | [2314151 · 图 9](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2314151.pdf#page=16) | 三轮分组横条。三轮得分按论文图 9 的 21 根横条末端测读。每格约 108.607 像素，单像素对应约 0.0092 分；近似数用于重绘。邻图 10 的七个公布均值与条形估读均值最大偏差小于 0.007 分。 |
| [C02](../examples/comparison/b1/C02/draw.py) | 哪两个特征的汇总得分最高，各自的 ± 数值是多少？ | [2314151 · 图 10](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2314151.pdf#page=16) | 带绿色分组的数值表。权重和 ± 数值逐行抄自论文图 10，保留全部三位小数。三轮原始值仅有图 9 可估读，图 10 的 ± 数值按出版值照录。 |
| [C03](../examples/comparison/b1/C03/draw.py) | 四种骑手条件下，三条赛道各需多少秒？各组最耗时的是哪条？ | [2209466 · 图 12](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/A/2209466.pdf#page=16) | 分组柱。逐柱转录 12 个原稿印刷数值，单位秒。女子、男子和两个专业类型是原文四个行名；男女的两条官方赛道配置有差异。 |
| [C04](../examples/comparison/b1/C04/draw.py) | 女子 UCI 赛道八个风向下完赛耗时怎样变化？最外圈哪两个风向相差最大？ | [2209466 · 图 13](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/A/2209466.pdf#page=18) | 按来风方位排列的环形分区。逐项照录风向八分区 × 三圈的 24 个印刷数和无风中心 2586 s。原图右侧把内、中、外圈都写成 1 m/s。正文仅确认三档为 1、2、3 m/s，无法据此唯一确定各圈与风速的对应。 |
| [C05](../examples/comparison/b1/C05/draw.py) | 两类一致判定和两类不一致判定各有多少条记录？ | [2507817 · 图 13](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/C/2507817.pdf#page=15) | 二乘二计数量表。按原图从上到下、从左到右逐格转录 4 个整数，两个方向的类别顺序均为 1.0、0.0。颜色取对应格子内部的众数。 |
| [C06](../examples/comparison/b1/C06/draw.py) | 五支代表队各自的获牌概率是多少，最高两队相差多少？ | [2507817 · 图 14](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/C/2507817.pdf#page=16) | 等角极坐标条。概率逐项取自紧邻的表 11。每一瓣的径向长度编码该队的独立概率，不以五队之和归一。 |

## 同数据换问

C01 与 C02 共享同一份七项特征表。查三轮排序与离散时保留单轮值；查最高两项和发表的 ± 数值时保留论文精度及未定义的统计口径。C03 另用原表全部 12 个用时追问四组跨赛道的极差，按差距排序可辨出仅隔 2 秒的两组。这幅[补充图的代码](../examples/comparison/b1/C03/paired.py)单独保存。

C03 与 C04 是同一骑行研究的不同模型情境。C05 与 C06 出自同一首次获牌模型，分别使用判定计数和逐队概率。各自依据不同的数据汇总。

## 揭图前的独立初画

独立作答者只拿到六个小问、精简数据表和当时的绘图指令。先封存主选及改选条件，再绘制六张初稿。初稿、忠实版和改进版只计各自对应的一张原图。下表按作答原文摘录，主选符合读图条件时可以不同于论文。

| 小问 | 独立初选 | 原稿用法 |
| --- | --- | --- |
| C01 | 采用带数值的矩阵表。三轮横向对齐，最右独列极差；各行按首轮得分降序。 | 三轮分组横条 |
| C02 | 按汇总得分降序绘制横向点图，右侧各行排齐原文的得分和 ± 数值。 | 带绿色分组的数值表 |
| C03 | 采用四行三列数表，每行用一处底色突出该行最大值。 | 分组柱 |
| C04 | 用按罗盘顺序排列的方向折线图。三个档位共用时间轴，无风用独立水平参考线标示。 | 按来风方位排列的环形分区 |
| C05 | 采用中性标签的 2×2 列联表，以浅底和粗体识别对角线上的一致组合。 | 二乘二计数量表 |
| C06 | 用从零起的独立横向条形，按概率降序排列并在条端标值，对首两队的端点差加括线。 | 等角极坐标条 |

[六道题面](../examples/comparison/b1/first-attempt/prompts.json) · [封存的选型](../examples/comparison/b1/first-attempt/choices.json) · [初画代码](../examples/comparison/b1/first-attempt/draw_first.py)

安装 matplotlib、numpy、pymupdf 后可从各样例目录运行 `python draw.py` 重建 faithful.pdf 和 variant.pdf。在 first-attempt 目录运行 `python draw_first.py` 可重建六份初稿。每题 meta.json 都记录来源、图号、原始文件指纹及精度。公开包保存代码、数值和出处，第三方论文、原图裁片和未揭盲题在本地底稿保存。

[第二组比较训练](comparison-b2.md)收录另外六张原图及揭图前独立选型。
