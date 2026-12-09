# 层级与构成专项

六张原图各有一张忠实版和一张改进版。T01、T03、T04 使用以往已揭图的案例做定向复训。其他三张使用本组新增图号。

| 案例 | 论文原页 | 读图任务 | 选型依据 |
| --- | --- | --- | --- |
| [T01](T01/draw.py) | [2020 F · 2013772 · 图 5](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2020/F/2013772.pdf#page=7) | 完整文化评价的两个领域各占多少？同一领域内哪些指标贡献最多？ | 同一分母、子项互斥且穷尽、各组总量可由子项求和时，可用按权重定角的嵌套扇区。忠实临摹的示意角度没有测量意义。 |
| [T02](T02/draw.py) | [2022 B · 2207864 · 图 4](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/B/2207864.pdf#page=5) | 五州用水分为哪三类？农业用水最多的州贡献了农业总量的多少？ | 已知几个互斥用途构成全部用水，小问直接问各占多少，保留原论文的饼图。再追问某一用途内部的贡献时，只展开这一块，以同色系明细饼直接相连。按题目分别核对两张饼的分母。 |
| [T03](T03/draw.py) | [2019 B · 1908286 · 图 6](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2019/B/1908286.pdf#page=13) | 医疗运输与道路调查各自优先考虑哪些信息？同一父类和子项在两项任务中如何变化？ | 当题目的阅读任务是循父节点找到子项，并对照各节点上报的两套权重时，沿用原图的树、层次顺序和节点内数值。即使印刷值存在加总差异，也可以在树上如实标注。 |
| [T04](T04/draw.py) | [2019 E · 1903455 · 图 2](https://raw.githubusercontent.com/Jackksonns/MCM-ICM-Outstanding-Papers/main/2019/E/1903455.pdf#page=5) | 十一项生态指标各属于哪一类服务？服务层与指标层各自的最高权重是什么？ | 先从论文或数据字典列出根、各父类与每条子项归属，再沿分支画出整棵树。同属关系用连线，生态对象用贴近分支的图符，两层独立权重写入各节点。交付前逐条从叶项向上追至父类及根节点。 |
| [T05](T05/draw.py) | [2022 D · 2218897 · 图 2](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2022/D/2218897.pdf#page=5) | 哪些指标属于流程、技术和人员？ | 只给类别和成员时，用等宽节点或连接线表示归属。不同分支的指标数不构成重要性权重。 |
| [T06](T06/draw.py) | [2023 E · 2314817 · 图 2](https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/E/2314817.pdf#page=5) | 光污染的三个子模型分别评估什么？ | 对题材本身解释模型过程的概念图，把源头、作用对象或指标实际衡量的事物画在对应位置。每个图符都要能追溯到小问或论文中的具体对象。平行分区只表达分类，只有可复核的权重才能编码为面积。 |

各目录保留 data.csv、prompt.md、lesson.json 和 source.json。运行 `python draw.py . out` 可生成忠实版和改进版。使用仓库 requirements.txt 中的数据绘图库；原生 PowerPoint 导出需要 Windows 桌面 PowerPoint，个别脚本另支持 LibreOffice。各案例脚本列出相应依赖。论文原件、裁图和原图对照册单独保存在本地底稿。
