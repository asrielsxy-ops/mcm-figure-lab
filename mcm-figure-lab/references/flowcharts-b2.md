# 流程图第二组

先问读者要追踪的是行动、数据还是物质。行动图核查每个停止与复评出口；模型融合图保留各层输入及同级模型的并行关系；物质循环图核对存量、流量、通量方向与符号。用题意决定节点与版式，保留读者据箭头推出结果的能力。

## F04　数据分析人才的招聘与复评

员工评估发现人才短缺后估算缺口，再按用人时限选择合同或直接招聘。两条路径汇合后重新估算缺口；未达到最优时返回员工评估。

把原图的合同与直接招聘两条路径分别放入短期和长期岗位卡，并用共同的返回线表示两类招聘完成后均需重新评估。采用原图的蓝色作为评估色，加浅琥珀色标识两种用人行动。

[任务与选型](../examples/flowcharts/b2/F04/prompt.md) · [重绘](../examples/flowcharts/b2/F04/faithful.json) · [改进](../examples/flowcharts/b2/F04/variant.json)

## F05　Wordle 尝试次数占比的双层模型融合

训练集用于训练 Ridge、LightGBM、XGBoost 和 Lasso，四个基模型各自输出一个预测，元模型据此得到某个尝试次数档的占比。

输入端用五块素色字母格呈现论文实例 EERIE；训练样本和新词都进入相同的词特征表示。四条基学习器通路在第二层汇合，另标原始特征直接进入元模型，输出明确为单个尝试次数档的占比。

[任务与选型](../examples/flowcharts/b2/F05/prompt.md) · [重绘](../examples/flowcharts/b2/F05/faithful.json) · [改进](../examples/flowcharts/b2/F05/variant.json)

## F06　土壤氮如何经过分解者和食物链回流

三个氮传递环节把有机氮、分解者、无机氮和食物链相连。食物链死亡及捕食中未同化的氮返回有机库；分解者死亡也单独回到有机库。

改进版把食物链置于地表线上方，土壤中的三个氮库置于下方。绿色箭头跨过地表，棕色箭头表示土壤内的转化，琥珀色短回路单独标示分解者死亡；五条路径保留原方向。

[任务与选型](../examples/flowcharts/b2/F06/prompt.md) · [重绘](../examples/flowcharts/b2/F06/faithful.json) · [改进](../examples/flowcharts/b2/F06/variant.json)

论文净图使用英文。训练对照页的三栏统一标为“原图”“重绘”“改进”。额外盲测比对标为“原图”和“Blind submission”。中文栏名属于对照页，导出独立流程图时去掉栏名。

在 skill 根目录运行 `python scripts/render_flow_pptx.py examples/flowcharts/b2/F06/variant.json F06.pptx` 可重建可编辑图。
