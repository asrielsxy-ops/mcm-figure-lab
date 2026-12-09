# 2014 A 整题试用

本目录保存本次原创交通仿真和三张正文图的定稿代码、原始计数、作图数据、英文图注及首稿独立编辑建议。镜像核验和省图理由见 [正文提要](paper-notes.md)。各图的投入数据、取舍和修订见 [首稿选图](first-plan.json) 与 [修订记录](changes.json)。

在本目录下用独立 Python 环境运行以下命令。第一行安装绘图依赖，后三行从同一份原始仿真计数生成三张图。原始计数来自本例定义的数值实验。

```sh
python -m pip install -r requirements.txt
python F01/draw.py input out/F01
python F02/draw.py input out/F02
python F03/draw.py input out/F03
```

在 Windows、Python 3.14.0 独立环境中，用发布包的 384 行原始计数重绘了三张定稿。F01、F02、F03 分别产生 12、36、24 行，全部作图 CSV 和英文图注与定稿逐字节一致。三张 PNG 的像素差均为零；三份 PDF 的矢量路径、文字位置和 144 dpi 渲染也逐一相符。[版本、输入哈希与逐图误差](reproduction.json)
