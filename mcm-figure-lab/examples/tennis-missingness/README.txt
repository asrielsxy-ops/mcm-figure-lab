2024 MCM C　温网逐点记录缺失值

中国人民大学 2401445 队，Outstanding Winner。原论文 Unveiling the Dynamics of Tennis，第 6 页图 3（Missing Value Distribution Plot）。
原图　https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2024/C/2401445.pdf#page=6
官方获奖记录　https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/results/
官方赛题与数据下载页　https://www.comap.org/membership/member-resources/item/momentum-in-tennis

重算方法
官方数据包的输入文件为 2024_Wimbledon_featured_matches.csv。每行代表一分，覆盖 31 场比赛、7,284 分。按原图顺序，逐列统计缺失的逐分记录数。这份数据实际用 NA 标记缺失，代码也识别空字段。零保留为有效数值。四列结果依次是 54、54、752、1,309。各字段可能在同一行同时缺失，柱高不可相加解释为有缺失的总分数。这里统计记录状态；不同字段中的 NA 可能有不同业务含义。

和原图的对应
保留四根柱、共同的零基线、四个原始字段的顺序、由浅至深的蓝色和框内的网球注释。重绘增加柱顶精确计数、样本范围和淡色网格。球员照片以两场真实对阵的文字替换。
编者注　原图将 Guido Pella 与 Mikael Ymer 并列，中间标有“vs”。逐点数据中，全场发球速度缺失的是 Daniel Elahi Galan 对 Mikael Ymer（1310 场，318/318 分）和 Guido Pella 对 Roman Safiullin（1311 场，170/170 分）。重绘的虚线框按赛题数据分别列出两场。

复用
依赖 Python 3.10+ 和 Matplotlib。解压后在文件夹中运行：
    python redraw.py
此命令从 plot_data.csv 和 match_context.csv 读取汇总值，生成网球缺失值.pdf。

如果已从官方页取得原始逐点 CSV，在该目录运行：
    python redraw.py --points 2024_Wimbledon_featured_matches.csv --save-tables
此命令从原始逐点数据重算图中的所有数字，并重新写入两张汇总表。可用 --output 指定输出文件，--preview 指定 PNG 预览文件。

本次使用的公开 CSV 副本
https://raw.githubusercontent.com/XiaoyanHe0713/MCM_Problem_C_2024/HEAD/Wimbledon_featured_matches.csv
https://raw.githubusercontent.com/JinChicheng/2024MCM_C/HEAD/Wimbledon_featured_matches.csv
两份下载文件的 SHA-256 均为 b1788d0ea169b65629b0e9fb0f91d007507b306e404507bbf90bd5f700a3c229。

附加核验
已实际下载 COMAP 公开资源页的 Problem Data ZIP。包内文件为 2024_Wimbledon_featured_matches.csv，与两份副本内容的 SHA-256 一致。ZIP 的 SHA-256 为 8d0094cd2beea21e011d4d31a82e3d0bbcf50a74b55191f76242698d1e374ac5。

读图校准练习
digitized-check.csv 是独立的近似读数示例。使用 864 × 1221 像素的整页渲染，页面左上为原点，线性纵轴以 0、1200 两刻度标定。像素到数值的换算为 (876.5 − y) × 1200 / 181；读一行像素约差 6.63 次。这是分辨率标尺，不是统计置信区间。最终 PDF 使用精确汇总表。
