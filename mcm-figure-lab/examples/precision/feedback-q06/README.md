# 单个总体的行业份额

本例根据第一轮混合验收 Q06 的用户反馈修订。读者既要看 17 个行业如何分配泄露成本，又要认出最高份额及只报上限的行业。图 10 的定量标签来自 2018 ICM F 题 93036 队论文，PDF 第 23 页。原稿的行业槽位等角，外半径随数值变化。修订稿采用等半径的环形饼图，按百分比确定扇区角度。[论文原页](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2018/F/93036.pdf#page=23) · [COMAP 奖项](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2018/results/2018_ICM_Problem_F_Results.pdf#page=2)

在本目录运行 `python draw.py input out`。脚本依赖 Python 和 Matplotlib，输出英文净图 PDF、PNG、英文图注和逐项绘图表。输入 `input/data.csv` 保存 17 条原印刷标签。核算扇区时，金融、工业各为 54°。15 个整数百分数合计 99%，对应的角度占 356.4°。余下 3.6° 以中性纹理标为绘图差额。娱乐和研究的中心标签分别保留严格上界，两项的角度在绘图表中留空。
