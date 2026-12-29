# 第二阶段 · 预测图

14 张新图按 5、5、4 张分三批审阅，当前已绘制 14 张。每张论文原图计一次。忠实版和创新版共用数据。

用户对 14 张预测图的整体绘制效果给予肯定。各批独立选图练习保存在下方。

## 按读图任务选预测图

| 读者要判断什么 | 选图所需的数据和取舍 | 案例 |
| --- | --- | --- |
| 历史从何处转为外推？ | 用有明确切点的时序图。多地点量级不同可按地点分面；临摹双轴时逐条核对各轴，分区底色和分界线都保留。 | P01、P11 |
| 预测有多不确定？哪种结果最常见？ | 有连续预测分布可画密度，有上下分位数可画点区间，有整数模拟频数则按整数画柱。用图例区分众数、中位数与区间。 | P02、P03、P04 |
| 每一类结果占多少？ | 独立预测各类百分数时，按原始百分数画条形可以直接比较。复现饼图时记录原数合计，并区分原标值与扇形几何占比。 | P13 |
| 何时触及阈值、追平另一条路径或发生反转？ | 需要两条对齐的序列和时间粒度。保留区段、单位和转折附近的数据；逐年模拟的交点只支持年尺度判断。 | P06、P09、P10 |
| 同一周期内干预前后怎样变化？ | 周期时间点允许多个值，画出干预时的跳变。平均序列按模型定义另绘一条。 | P07 |
| 哪个预测偏离实际，偏差集中在哪里？ | 有逐分或逐船配对值可呈现原值与预测。有带符号的残差且要找偏差对应的估价，画残差对估价的散点并保留零线。 | P05、P08、P12 |
| 整季留出的两种结果怎样变化，哪季差得最多？ | 同一纵轴的双序列保留时间顺序。若只需按差距排名，可按绝对差排序画差值条。关心两端原值时可试同轴分组柱。率差用百分点。 | P14 |

## 第一批

用户已整组认可并同意进入下一批。

| 样本 | 问题 | 原稿 | 数据及读图条件 | 创新版 |
| --- | --- | --- | --- | --- |
| [P01](../examples/forecast/b1/P01/redraw.py) | Wordle 上报人数从哪一天开始外推？ | [2318036 图 4](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2318036.pdf#page=10) | 原文给出的 3 月 1 日预测为 19,367 人。线形按图测读，图上末点比该日刻度早约一天。 | 在首个外推日加一个与模型曲线同色的空心菱形，保留原有实线、虚线和末点标值。 |
| [P02](../examples/forecast/b1/P02/redraw.py) | 给定单词 EERIE，三项预测分布如何变化？ | [2322645 图 11](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2322645.pdf#page=18) | 红线给定 EERIE，黑线对历史用词平均。六条轮廓按图读取，红线的三个中位数取自论文表 1。 | 把 23,884 人、2,683 人和 11.25% 分别标在对应面板的底轴，沿用红线色。 |
| [P03](../examples/forecast/b1/P03/redraw.py) | 九个国家的 2028 年奥运奖牌预测范围有多宽？ | [2505964 图 6](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/C/2505964.pdf#page=12) | 九国的 36 个区间端点来自表 1 的 2.5% 和 97.5% 分位数。两面板分别使用总奖牌和金牌刻度。 | 沿用误差线的描边色，在美国两项预测区间的上下端加细圈，便于对照两个面板。 |
| [P04](../examples/forecast/b1/P04/redraw.py) | 下届奥运会最可能有几个国家首次获牌？ | [2503389 图 9](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/C/2503389.pdf#page=14) | 模拟频数按柱高估读。众数为 3 国，中位数为 4 国，原图标出 95% 范围为 1 至 8 国。 | 在最高柱上标出 Mode 3（众数），便于和中位数 4 的红色虚线区分。 |
| [P05](../examples/forecast/b1/P05/redraw.py) | 留出的一场网球比赛中，势头预测偏差在哪里？ | [2416613 图 12](https://raw.githubusercontent.com/Lubiyangka/MM-LSTM/main/2416613.pdf#page=20) | 111 对点中有 81 个真实点被预测点遮挡，按两者重合估读。重算 R² 为 61.51%，与正文一致。论文未给预测提前量。 | 在第 109 分连接真实值和预测值，用原色细圈标出两端。该处的相对斜率相差约 4/3。 |

[独立选图练习与揭图对照](../examples/forecast/b1/blind.md) · [本批数值核验](../examples/forecast/b1/check_values.py)

## 第二批

用户已要求进入第三批，未提出逐图修改意见。

| 样本 | 问题 | 原稿 | 数据及读图条件 | 创新版 |
| --- | --- | --- | --- | --- |
| [P06](../examples/forecast/b2/P06/redraw.py) | 来水恒定时，两座水库从哪天起供水不足？ | [2211922 图 7](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/B/2211922.pdf#page=11) | 按图测读，第 59 天供需相等，第 60 天首次低于需求；正文另写供水可维持至第 61 天。 | 用补水区段的深蓝色圈出供需交点，保留原图右上角的补水示意、引线和说明。 |
| [P07](../examples/forecast/b2/P07/redraw.py) | 五年一轮的采伐下，百年末森林固碳量是多少？ | [2209563 图 10](https://raw.githubusercontent.com/bigD233/2021ICM-F-2209563/main/2209563.pdf#page=16) | 第 100 年的平均线约为 650 Mg/ha，蓝线在该次采伐前后约为 677 和 629 Mg/ha，均按图估读。 | 只圈出橙色平均线的百年末点，保留同年的蓝色竖直回落和原图绿色边框。 |
| [P08](../examples/forecast/b2/P08/redraw.py) | 已有估价模型用于香港二手帆船，哪艘偏差最大？ | [2330646 图 9](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/Y/2330646.pdf#page=16) | 两种船型各 9 艘。挂牌价与表 5 核对，估价按柱高测读；两面板各用自己的纵轴。 | 在单体船编号 5 的橙柱旁标出估价减挂牌价约 −0.33M，对应挂牌 148 万、估价约 115.1 万。 |
| [P09](../examples/forecast/b2/P09/redraw.py) | 在模型预测中，文莱的改革路径何时追上基准？ | [2311517 图 14](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/F/2311517.pdf#page=21) | 2077 年取自论文正文。两条绿色 GDP 曲线在 2070 年代中期贴近；遮挡下无法分辨的蓝线读数在数据表中留空。 | 沿原有的竖向引线标出 2077，用橙色细圈定位作者报告的恢复年份。 |
| [P10](../examples/forecast/b2/P10/redraw.py) | 重旱情景下，群落总重量每年都低于常态吗？ | [2303950 图 10](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/A/2303950.pdf#page=18) | 四条模拟轨迹各有 41 个年度读数。第 55 年的群落总重量按图约为常态 416.5 kg、重旱 500.2 kg。 | 填实第 55 年的橙色圆点，在同年刻度下加同色短线。这是图示年份中重旱总重量唯一超过常态的一年。 |

[独立选图练习与揭图对照](../examples/forecast/b2/blind.md) · [本批数值核验](../examples/forecast/b2/check_values.py)

## 第三批

本批绘制效果随预测专项获得用户整体肯定。

| 样本 | 问题 | 原稿 | 数据及读图条件 | 创新版 |
| --- | --- | --- | --- | --- |
| [P11](../examples/forecast/b3/P11/redraw.py) | 两个地点的夜间光照，从哪一年起外推，走势有何不同？ | [2312411 图 15](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/E/2312411.pdf#page=20) | 以 2023 年为界，之后 50 个年度点延伸至 2073 年。末点估读为地点 2 约 3.2（左轴）、地点 28 约 91.5（右轴）。 | 在红线末点加同色细圈，标出地点 2 趋于平稳的位置。保留历史区底色、分界虚线和两个纵轴。 |
| [P12](../examples/forecast/b3/P12/redraw.py) | 留出的单体帆船中，最大的估价残差出现在哪里？ | [2332142 图 8](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/Y/2332142.pdf#page=13) | 论文随机留出 25% 的样本。图上最大正残差约 +10.70 万，对应估价约 19.67 万。作者未说明残差的相减顺序。 | 只给绝对残差最大的绿色点加同色细圈。保留蓝色零线和两轴不同的科学计数倍率。 |
| [P13](../examples/forecast/b3/P13/redraw.py) | 猜 EERIE 时，模型预计第几次猜中的人最多？ | [2311035 图 12](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2311035.pdf#page=14) | 第五次猜中占 34.4803%。七项独立预测合计 99.3048%，原标值照录，仅将扇形角度按总和折算成整圆。 | 用第五类原有的绿色，在 34.4803 和图例「5 tries」下各加一条短线，帮助对上深浅接近的绿色。 |
| [P14](../examples/forecast/b3/P14/redraw.py) | 整季留出验证时，哪一季的评委与观众淘汰一致率差距最大？ | [2627351 图 12](https://raw.githubusercontent.com/alectimison-maker/2026MCM-ICM_C/main/2627351_submitted_paper.pdf#page=22) | 从原稿矢量坐标读取 34 季。第 22 季评委约 42.9%、观众约 14.3%，两者相差约 28.6 个百分点。 | 沿用原蓝色圆点和绿色方点，在第 22 季的两端加细框，并用蓝色短虚线连接。 |

[独立选图练习与揭图对照](../examples/forecast/b3/blind.md) · [本批数值核验](../examples/forecast/b3/check_values.py)

在各案例目录执行 `python redraw.py` 可生成两份单页矢量 PDF。作图环境见 [README](../README.md)。数据依据、论文页码及归档版本指纹见[逐图台账](figures.jsonl)。
