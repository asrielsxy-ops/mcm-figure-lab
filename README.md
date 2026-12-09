# 美赛科研绘图 · MCM Figure Lab

这是一个供 Codex 调用的科研绘图 skill。给它赛题、模型说明和计算输出，它会先解释哪些问题值得画图，再生成论文插图、作图数据或可编辑的 PowerPoint 流程图。

**版本**　`v0.1-rc1`。运行指令、参考和案例均在 [mcm-figure-lab](mcm-figure-lab/) 内。历史训练记录、论文出处和案例入口见[案例目录](mcm-figure-lab/README.md)。

查看一次从整道赛题到论文插图的过程，可从 2014 A 交通模型试用开始。目录保留模型、模拟原始计数、三张图的选图理由、作图代码和独立编辑反馈。整题案例使用其目录内锁定版本的 NumPy、pandas、SciPy 和 Matplotlib。混合验收记录可单独查阅。[整题试用与依赖](benchmarks/whole-problem-2014A/README.md) · [混合验收与评测索引](benchmarks/README.md)

## 在 Codex 中使用

将仓库内的 **`mcm-figure-lab` 子目录整个复制**到你项目的 `.agents/skills/`。安装后应能找到 `.agents/skills/mcm-figure-lab/SKILL.md`。在该项目打开 Codex，输入下面的请求，再附上赛题、数据和模型输出。[Codex 本地 skill 目录说明](https://developers.openai.com/codex/skills/)

> 请用 $mcm-figure-lab 阅读题面、模型说明和原始结果。先列出哪些问题需要图，哪些用表格或一句话更清楚。逐图说明数据来源、分母、估读值和精度；我确认后再绘制。

## 从数据生成两张图

在仓库根目录运行。以下为 Windows PowerShell 示例，使用 Python 3.14 的虚拟环境。在 macOS 或 Linux 上可使用对应环境的 `bin/python` 运行相同脚本。

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r mcm-figure-lab/requirements.txt
.venv/Scripts/python mcm-figure-lab/examples/precision/feedback-q06/draw.py mcm-figure-lab/examples/precision/feedback-q06/input generated/industry
.venv/Scripts/python mcm-figure-lab/scripts/render_flow_pptx.py mcm-figure-lab/examples/editable-flow/graph.json generated/museum.pptx
```

- 行业占比案例生成 PDF、PNG、英文图注和作图表。15 个整数标签合计 99%；剩余角度用纹理分隔，两个仅报告上限的行业在环心保留 `<1%`。[数据与出处](mcm-figure-lab/examples/precision/feedback-q06/README.md)
- 博物馆案例从 JSON 生成三节点流程图。用 PowerPoint 改节点、拖动形状，两条箭头仍绑定对应图形。[输入关系](mcm-figure-lab/examples/editable-flow/graph.json)

Windows 已安装桌面 PowerPoint 时，下面的命令还可复现 Q08 的完整求学与就业状态图，并导出矢量 PDF 和 PNG。其他历史案例按其目录说明安装额外依赖；不同系统字体可能改变局部字宽。

```powershell
.venv/Scripts/python mcm-figure-lab/examples/editable-flow/feedback-q08/draw.py mcm-figure-lab/examples/editable-flow/feedback-q08/input generated/lifecycle
```

## 检查复现

在新解压的目录中运行 `.venv/Scripts/python verify_quickstart.py generated/check`，可核对冻结文件清单、两例的数据与可编辑连接。Windows 桌面 PowerPoint 可用时，加 `--powerpoint` 同时核查 Q08 的 16 条转移、绑定连接和矢量输出。[冻结文件哈希](release/runtime.sha256) · [已验证环境与结果](release/quickstart.json)

2022–2026 年论文索引收录 205 条 O 奖和 18 条 F 奖记录，F 奖仅覆盖已核实的子集。184 条记录有本地 PDF，另有 39 条只记录来源入口。逐图台账含 136 条复现记录和 1 条设计参考。逐篇出处和逐图数源可按队号与图号查询。[论文索引](mcm-figure-lab/references/papers.csv) · [逐图台账](mcm-figure-lab/references/figures.jsonl)

论文全文、原图裁切与本地验收对照册由维护者在发布目录外保存。引用或再分发论文材料时请查看原始来源的授权说明。[COMAP 使用说明](https://www.comap.org/permissions-use)

从当前检出目录重建发布包时，运行 `python pack_release.py`。脚本核对运行文件哈希，按清单将源码与数据写入 ZIP；固定顺序、时间戳和存储方式，便于比对整个归档的 SHA-256。生成的 ZIP 位于仓库上一级目录。[发布清单](release/project-files.txt)
