# 立体图与局部放大图四题盲测

基于已冻结的 Skill 和匿名小问，先锁定选型，再绘图、锁定首次作答，仅用图面复读后揭图。R1、R2 的论文原作使用立体图，R3、R4 使用同一批观测的局部放大。专项图型命中与读图效果分别评价。

| 题号 | 论文 | 留出层级 | 首次图型命中 | 题意、数据、读图、改选（各2分） | 合计 | 读图任务 |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | 2025 B，2509557，图 12 | 新论文留出 | 否 | 2,2,2,2 | 8/8 | 通过 |
| R2 | 2026 A，2618526，图 9 | 整道赛题留出 | 否 | 2,2,2,2 | 8/8 | 通过 |
| R3 | 2024 A，2425397，图 18 | 整道赛题留出 | 是 | 2,2,2,2 | 8/8 | 通过 |
| R4 | 2022 C，2224507，图 7 | 新论文留出 | 是 | 2,2,2,2 | 8/8 | 通过 |

## R1　连续二十季的游客与两项收入

从图读出 2020 年第一至第三季约减少 140 百万人。2024 年第一季游客较少、旅游收入较高，住宿收入约高 60 个十亿货币单位。 原稿将季度、指标、数值排成立体柱阵。首次作答自选共用季度轴的三行点线图，读数正确，未命中立体图型。 图 12 部分后排柱受遮挡。取同页图 13 相同系列的色带边界之差并与可见柱校对。约 60 个估读值，单值约 ±10、两值之差约 ±20。

执行了真实三维正交投影，用三层折线代替论文的三层柱。层距在此视角下较浅，精确读数依赖附表；图表混排和底部说明偏离既有偏好。 年度走势和二十个季度都保留。图下方的数列可查到游客约减少 140 百万人，以及 2024 年两个季度住宿收入相差约 60 个十亿货币单位。

[论文原页](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/B/2509557.pdf#page=21) · [题面](../examples/evaluation/spatial-detail-01/R1/input/prompt.md) · [选型](../examples/evaluation/spatial-detail-01/R1/choice.json) · [首次作图](../examples/evaluation/spatial-detail-01/R1/draw.py) · [盲读](../examples/evaluation/spatial-detail-01/R1/readback.json)

## R2　温度和轻负载功率怎样共同影响电池续航

1.00 W 下两次升温约增加 30 和 10 分钟。10 °C 时升至 1.84 W 约损失 225 分钟。暖区的小增量与估读误差同量级。 原图以温度和功率为底面、续航为高度。盲画自选四条按功率区分的共轴折线；能直接比较采样点，两条底轴形成的响应面没有在首次作答中体现。 仅从原图可标定的轻负载带估读 4 档功率 × 10 个温度，共 40 点，单点误差约 ±10 分钟。原图中高功率下的失效边界超出本题数据范围。

在 4 × 10 采样网格上作三维曲面。橙线突出 1.00 W 的升温响应，蓝线突出 10 °C 的负载响应。测验只覆盖原稿中可可靠读出的轻负载部分。 四个锚点约为 475、505、515 和 280 分钟。图中两条截线支持核对三处差值；暖区的 10 分钟增益只宜看量级。

[论文原页](https://raw.githubusercontent.com/zenith8366/MCM-ICM-A/main/2026%E7%BE%8E%E8%B5%9B%E7%89%B9%E7%AD%89%E5%A5%96/2618526_%E6%81%A2%E5%A4%8D%E6%9D%83%E9%99%90.pdf#page=18) · [题面](../examples/evaluation/spatial-detail-01/R2/input/prompt.md) · [选型](../examples/evaluation/spatial-detail-01/R2/choice.json) · [首次作图](../examples/evaluation/spatial-detail-01/R2/draw.py) · [盲读](../examples/evaluation/spatial-detail-01/R2/readback.json)

## R3　五个种群受扰后的长期走势和两处低谷

可变设定在第 78 年降到约 1.20，固定设定在第 77 年降到约 1.65。幼体竞争者均上升；两种设定分别用 18 和 22 年恢复。 论文按情景分面，每幅配两个内嵌窗。盲画改为按种群分行，灰色标出母图时段，右侧两处细节与左侧对应。逐组对比方便，跨行读量值时需留意不同纵标。 从原图估读两个情景各 150 年的五个种群。辨认不了的点保留为空，谷底时间容差约一年。恢复时长取同页表 5。

[论文原页](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2024/A/2425397.pdf#page=18) · [题面](../examples/evaluation/spatial-detail-01/R3/input/prompt.md) · [选型](../examples/evaluation/spatial-detail-01/R3/choice.json) · [首次作图](../examples/evaluation/spatial-detail-01/R3/draw.py) · [盲读](../examples/evaluation/spatial-detail-01/R3/readback.json)

## R4　五年账户资产与六月两种策略的差额

盲读定位到 2020 年第三季度，高点约 1,690 美元。6 月 14 日重调账户约 1,418、经典账户约 1,409 美元，相差约 9 美元。 首次盲画自主选了与原图相同的左上内嵌窗。母区框与引线交代日期，窗内沿用两种策略的线色和单位。原稿细窗覆盖整个春夏，盲画集中展示六月。 图 7 的总览和局部各按本身的刻度取数，共 609 个采样日期。总览约 ±8 美元、局部单点约 ±3 美元；季度高点由图面采样确定。

[论文原页](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/C/2224507.pdf#page=12) · [题面](../examples/evaluation/spatial-detail-01/R4/input/prompt.md) · [选型](../examples/evaluation/spatial-detail-01/R4/choice.json) · [首次作图](../examples/evaluation/spatial-detail-01/R4/draw.py) · [盲读](../examples/evaluation/spatial-detail-01/R4/readback.json)

本轮四题单列为已揭图的评测。训练台账仍有 76 张完整复现。指定三维的补测沿用同一匿名数据，记录执行能力，单独保存，不增加首次自主命中数。

受测 ZIP 的 SHA-256 为 `e1db8aef543cea54cdedafe5ba9634e3c4bd14f5cbe3c4b42684726bca3db40c`。复跑环境需安装 matplotlib、numpy 和 pandas。在各题目录运行 `python draw.py --input input --output chart.pdf`。存在补测时，在该题目录运行 `python directed/draw.py --input input --output directed.pdf`。

## 用户反馈与修订

| 题号 | 用户反馈在后续选图中的用法 | 可复跑的示例 |
| --- | --- | --- |
| R1 | 在季度这类独立时段上逐期对照多组汇总值，优先分层立体柱阵。从零线读每根柱的高度，保留各组单位，并在柱旁给出关键读数。 | [季度柱阵](../examples/evaluation/spatial-detail-01/R1/feedback/draw.py) |
| R2 | 曲面用鲜明的有序色阶表示分钟数，左侧竖直色标与数据面共用取值范围。原稿中的色标在右侧，本项目按用户指定放在左侧。 | [续航曲面](../examples/evaluation/spatial-detail-01/R2/feedback/draw.py) |
| R3 | 沿用论文按情景分成两幅的方式。可变和固定情景各画五条种群曲线，同一种群两幅同色，横纵轴范围、刻度及扰动区的取值范围一致。 | [分情景的种群曲线](../examples/evaluation/spatial-detail-01/R3/feedback/draw.py) |
| R4 | 用户认可首次盲画。总图有空白角、时间序列的细差又难以读取时，沿用源框、引线和内嵌窗的组合。 | [获认可的首次作图](../examples/evaluation/spatial-detail-01/R4/draw.py) |

R3 的第一版反馈修订把十条曲线叠在同一主图，并共用一个放大窗。用户在复核时指出图面过挤。第二版据此将每个情景的五条轨迹放入各自的主图。后续选图以每幅约 4–5 条可独立追踪的曲线作为容量参考，线条更少时也按论文版宽核对遮挡。

前三份为揭图后按反馈绘制的修订，从各题目录运行 `python feedback/draw.py --input input --output feedback.pdf`。四题的首次选型和成绩见上表。
