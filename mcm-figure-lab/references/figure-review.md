# 把底表、图元和交稿文件核对起来

有 Matplotlib 源码和底表时，可在出图脚本末尾调用 `scripts/figure_review.py`。没有源码的原稿、手工读数、PowerPoint 和不支持的图层依旧按来源、图面与版心核验。只对受信任的本地文件运行脚本。

## 第一次接入

先确定行键、单位、系列、筛选条件和显示顺序。核对用的数组单独从原表按键取值。用同一份已经排错序的绘图数组来证明自己正确，无法发现错位。未知数保留缺失，显示精度遵循[数源约定](source-precision.md)。输入可能变化时，在读取前固定快照，先完成模型重算或上游版本核对。

在 Skill 根目录可直接运行这个最小例子。示例用三个模拟值演示数据绑定。已有脚本可将脚本目录加入 Python 模块搜索路径，然后用 export 替换原先的 savefig 调用。

```python
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scripts.figure_review import export, verify

run = Path("trial-01")
run.mkdir(exist_ok=False)
table = run / "input.csv"
table.write_text("stage,gain\n1,45\n2,56\n3,49\n", encoding="utf8")
with table.open(encoding="utf8", newline="") as src:
    source = {int(r["stage"]): float(r["gain"]) for r in csv.DictReader(src)}
x = sorted(source)
fig, ax = plt.subplots(figsize=(5, 3.1), layout="constrained")
line, = ax.plot(x, [source[i] for i in x], "o-", color="#009879", label="Gain")
ax.set(xlabel="Stage", ylabel="Gain (USD)", xticks=x)
checks = [("line", line, [1,2,3], [source[i] for i in (1,2,3)], "Gain")]
report = export(fig, checks, run/"F01", sources=[table])
plt.close(fig)
print(report["issues"])
print(verify(run/"F01.review.json"))
```

按图号输出 PDF、PNG 和 `.review.json`。有同名结果时选择新的运行目录，保留首稿。正式交付同时传入直接依赖的作图表、参数和脚本。声明过的文件在导出开始后改变、缺失或被替换时可查到。搬移时保留相对路径。复核整个目录可运行 `python scripts/figure_review.py trial-01`。此命令只查指定目录这一层的已有报告与文件指纹，还需对照预期图号清单查漏。退出码 1 表示需复核，缺少全部报告会报错。不会自动重画。

## 绑定哪些量

每条记录按 (类型, Matplotlib 对象, 横坐标, 纵坐标, 预期系列名) 填写。名称应和公开 label 一致。匿名系列用下划线前缀。没有可见标签时自行核实系列。

| 类型 | 对象 | 横纵预期值 |
|---|---|---|
| line | Line2D | 实际绘制的 x、y，含单位变换 |
| scatter | PathCollection | 每个点的 x、y，顺序对应同一观测 |
| bar | BarContainer | 每根柱的水平中心、高度 |
| barh | BarContainer | 每根柱的宽度、竖直中心 |
| image | imshow 的 AxesImage | None、按行列顺序的二维数值矩阵 |

- 分类轴和格内值可另传 `labels=[("cities", [t.get_text() for t in ax.get_xticklabels()], city_names)]`。把各维顺序、单位、显示舍入和色标端点也查一遍。需要时先 `fig.canvas.draw()`。仅做画布预检可调用 `review(fig, checks, labels=...)`。
- 默认数值容差为 rtol=1e-8 和 atol=1e-9。按源表精度说明任何放宽。估读范围、曲线横向定位误差和模型不确定性另计。数值对应不能证明假设或模型成立。
- 局部放大可用 `cropped={"Zoom"}` 声明特定系列，跳过该系列整项的越界提示。另验视窗范围、全图位置和被排除的量级。只在图面允许其他语言时使用 `english=False`。
- `series` 与 `values` 统计已绑定对象和纵向值或矩阵元素的数量。横坐标另核，不重复计数。对照系列清单补查漏绑。普通柱的非零基线、图例别名、换算刻度和截断色阶等都可能有正当用途。结合原图和题意判断，保留复核理由。确认错误后沿用冻结输入，优先改动受影响的图。

## 印刷点距与堆叠起点

只在需要读者区分相邻点的位置指定检查。例如有两根要分别读出、置信界离样本很近，或前后两条曲线的记号几乎重合。在同一幅已布局的图上，`review` 或 `export` 可加以下参数。

```python
separations=[("Near roots", dots, 0, dots, 1, 0.8)], print_width_pt=450
```

每组按名称、第一个图元及从零起的索引、第二个图元及索引、希望印刷时保留的边缘空隙（磅）声明。图元可以是两组不同的二维 scatter 或带点折线。默认按画布宽度计算。报告列出中心距和扣除两点半径及描边后的近似空隙，负值表示可能重叠。给出的 0.8 只是示例。该量适用于等比排入版心的常规圆点，其他形状只能粗估。裁切、局部错位、颜色对比、稀疏标记和三维遮挡需另查。三维先检查最终二维投影。点距不足时复核清楚的局部图是否已承担分辨任务。

横向条形 `barh` 的两个预期数组按 **宽度、纵向中心** 给出，竖向柱 `bar` 按 **横向中心、高度** 给出。普通柱默认从零开始。堆叠或浮动条可用 `bar_bases={"Missed": found}` 显式给出对应系列的起点数组，由独立底表按行键取得。未声明的非零基线仍会提醒。名称应唯一，长度和顺序与条形对应。建议再核对分段和、分母及条形最窄一段在最终宽度下是否被其他线盖住。

## 交付前再看成图

页面边界和相撞检测基于画布文字框。曲线与点、图例遮挡、图例映射和部分固定数字刻度可获得提示。导出后还检查 PDF 页数、可选中文字与空白页迹象。原生 PPT 另验文字、连线端点和实际渲染。正文中按最终栏宽看一次，逐个试读问题所需的数与关系。

这些检查没有从 PDF 反推原始数据。没有绑定的图层、引线、误差区间、色彩语义、非规则刻度、复杂变换、图片内的字以及不同渲染器造成的位移，都可能漏检。缺少自动提示时仍要人工试读。记录选图、数源和绘图三项结果，审美评价留给独立评阅。

## 换一组数据检查局部图

当放大框、端部或重复对象跟随模型结果变化时，从当前对象读取身份、位置、数值和颜色。挑一组会更换对象的输入复画，检查局部和主图仍指向同一个对象。相同尺寸可能对应不同种类，仅核对长度会漏掉这种错误。若能取到矢量图层，可直接从成图反算一组读数。多解时允许保留一张代表图，其余只用于核验。

## 局部图的标记是否盖住待查数据

若目标恰好是细边界或纹理，可尝试将数值放在框外，用两对对齐刻线或三角指针定位。标记不影响阅读时就地保留。1998 A 的三幅放大图中，十字中心虽留空，线臂和标签仍遮住邻近灰度。只核对插值公式或嵌入图层不能发现这一点。

对于没有旋转、没有平滑显示且有参考矩阵的 PDF 局部图，可选用 `scripts/crop_review.py`。向函数传入来自底表的预期**显示色**，按实际灰度窗或色标预先生成 uint8 的 H×W 灰度或 H×W×3 RGB 数据。第一行在最上。矩形四个数是从页面左上起算的左、上、右、下位置，单位为磅，不含外框。

```python
from scripts.crop_review import check
report = check("figure.pdf", display, [7, 176, 143, 261], page=0, scale=4, tolerance=0)
```

函数需要 NumPy 与 PyMuPDF。它将最终页面局部渲染，在每个样本中心检查 RGB，返回总数、差异数、最大色差和部分行列号。放大率需足够区分像素。若有差异，先排除坐标方向、缩放、抗锯齿和颜色量化的影响，再看引线与文字。检查只覆盖中心，零差异不能保证整幅图无遮挡。标注有其用途时，依据实际读图要求决定保留与否。
