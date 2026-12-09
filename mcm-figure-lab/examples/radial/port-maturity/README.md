# 港口成熟度雷达图 · 图 9 复现

默认生成论文图 9 的复现。圆网格、径向刻度、点位、分面编号均按原稿绘制。每幅由圆心向外有五个刻度数字，数据顶点只通过位置表示。图外沿用原稿的 (a) V₁、(b) V₂、(c) V₃。[2022 年 D 题 O 奖论文，2218897 队，第 20 页](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/D/2218897.pdf#page=20)

## 作图与复核

在此目录执行 `python draw.py --output-dir build`，生成 `build/none.pdf` 与 `build/none.png`。文件名中的 none 表示没有顶点标签，三个面板仍各有五个刻度。外框和圆网格宽 0.32 pt，数据轮廓宽 0.80 pt。画面保留原稿的红、绿、蓝、35% 的填充不透明度、圆点、斜体指标名与下方分面编号。为保证缩印可读，长轴名可在各自轴端换行，紧邻的外圈刻度可微调间距。

`printed_geometry.json` 为由原始 PDF 独立测得的轮廓坐标、末点和各圈半径；`data.csv` 保存同页表 5 的 16 项评分。已安装 PyMuPDF 和 NumPy 且有同版论文时，可执行 `python check_fidelity.py build/none.pdf --source paper.pdf --data data.csv --out audit.json`，核对圆网格、线宽、色彩、标志点、完整文字和各圈刻度。运行 `python ../../../scripts/check_radar_colors.py build/none.pdf palette.json` 可只检查系列颜色。

## 原图刻度与表值

从内向外，原稿第一、三幅标 60、70、80、90、100，第二幅标 30、50、70、90、100。本例作为原图复现，按论文印刷值排刻度。第三幅的实际点位更接近 30–100 分的标尺，原轮廓的末段也稍偏离首点。该印刷现象随原稿留存，不从该幅的刻度反推具体评分。需要定量分析时，以表 5 为据；脚本另支持 `--scale table` 从表值绘图。

本次修订与历史已封存的盲画分开留档。后续独立绘图按用户的读数问题决定是否给顶点标分；各类论文样本频数可查[原稿标值观察](../../../references/radar-labels/README.md)。
