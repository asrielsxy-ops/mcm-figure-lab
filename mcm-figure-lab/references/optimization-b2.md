# 优化图训练 · 修订后第一组

本组新增六张原图，累计 73 张。两道整题留出盲测另外计数。各题目录的 data.csv、draw.py 和 meta.json 记录重绘数据、生成脚本、论文定位和估读依据。

| 图号 | 论文原图 | 揭图前选型 | 对照原稿后的处理 |
| --- | --- | --- | --- |
| [T07](../examples/optimization/b2/T07/draw.py) | [2022 E · 2223269 · 图 8](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/E/2223269.pdf#page=20) | 两幅同序的水平条形图左右并排，五个采伐阶段逐行对齐，面积与蓄积量各用零基线。 | 保留两条绿色轨迹与原图例，修正首期年份，图例补明各自所用纵轴，两条线各用同色小点标出本系列峰值。 |
| [T08](../examples/optimization/b2/T08/draw.py) | [2022 E · 2216618 · 图 11](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/E/2216618.pdf#page=21) | 自然寿命为横轴、总固碳量为纵轴的单曲线，标出给定峰点。 | 保留亮蓝曲线与红色峰值，将原有峰值标注移到投影线左侧，调整主线粗细，并修正纵轴词间空格。 |
| [T09](../examples/optimization/b2/T09/draw.py) | [2025 B · 2502617 · 图 7](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/B/2502617.pdf#page=15) | 上下两幅候选散点图，共用经济收益横轴，各用社会收益或环境收益的原单位作纵轴。 | 保留原有三组横排投影及三套色标，精简分面文字，增大轴刻度与色标字号，便于同页读第三目标。 |
| [T10](../examples/optimization/b2/T10/draw.py) | [2025 B · 2504448 · 图 10](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2025/B/2504448.pdf#page=15) | 五行共用年度横轴的点线小图，各指标保留原单位，单独标出第 3 年的值。 | 游客单位按表 3 校正为万人，横轴只留实际年份。加粗原蓝、黄绿色相的两条单线并提高饱和度，省去总标题及重复的分面文字。 |
| [T11](../examples/optimization/b2/T11/draw.py) | [2022 A · 2216547 · 图 19](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/A/2216547.pdf#page=21) | 同一图框叠加团队和个人的沿程功率线，分别标记前段谷值和路线中点。 | 把同一路线、同一单位的两组功率叠入共同坐标框，保留红绿系列色并用实线和虚线帮助辨认。 |
| [T12](../examples/optimization/b2/T12/draw.py) | [2022 C · 2205329 · 图 7](https://raw.githubusercontent.com/lhj-lhj/2022-MCM-ICM-Finalist/main/2022_02_22_%E6%95%B0%E5%AD%A6%E5%BB%BA%E6%A8%A1%E7%BE%8E%E8%B5%9B%E8%8E%B7%E5%A5%96%E8%AE%BA%E6%96%87.pdf#page=10) | 横轴风险、纵轴小数收益的边界曲线，按边界原有顺序连接估读点，单独标出所选组合 M。 | 保留粉色外围、蓝色边界及 M 标记，将收益轴的小数刻度改成百分比，便于直接读出约 2%。 |

在先看题面和数据的选图中，T08 选择带峰点的响应曲线，T11 选择同框的沿程功率线，T12 保留了风险收益边界的转折。T09 初选上下两幅，T10 初选五行；对照原稿后分别采用三幅横排投影、两行两列。后续同类题按论文版宽先试横排或矩阵，再决定能否少画一幅而完整回答小问。

[六题独立选型](../examples/optimization/b2/choices/choices.json) · [两道额外盲测](optimization-b2-holdout.md)
