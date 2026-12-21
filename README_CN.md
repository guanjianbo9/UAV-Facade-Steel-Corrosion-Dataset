# 建筑外立面钢支撑构件锈蚀无人机影像数据集

[English](README.md)

本数据集包含同一栋建筑的1,447张无人机影像，主图尺寸均为4,000 × 2,250像素，配有YOLO格式的目标检测框标注。v1.0.1 版本面向建筑外立面钢支撑构件的可见表面锈蚀单类别检测任务，包含4,755个锈蚀标注框。

## 数据集下载

[v1.0.1 标注发布版本](https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/releases/tag/v1.0.1) 包含单类别检测框标注、类别映射、实际实验划分及核查文件。图像复用 [v1.0.0 版本](https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/releases/tag/v1.0.0) 中此前发布的五个完整图像压缩包，内容保持一致。

| 压缩包 | 内容 |
|---|---|
| `images_train_part1.zip` | 固定训练集影像第一部分 |
| `images_train_part2.zip` | 固定训练集影像第二部分 |
| `images_train_part3.zip` | 固定训练集影像第三部分 |
| `images_val.zip` | 固定验证集影像 |
| `images_test.zip` | 固定测试集影像 |

`asset_manifest.csv` 记录这五个压缩包的准确文件大小和SHA-256校验值。完整数据集需要全部五个压缩包。

### 方法一：自动下载及校验

克隆 v1.0.1 标注发布版本，在仓库目录中执行以下命令。下载脚本要求Python 3.10或以上版本，只使用Python标准库。参数 `--tag` 表示图像压缩包所在的发布版本。

```sh
git clone --branch v1.0.1 https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset.git
cd UAV-Facade-Steel-Corrosion-Dataset
python scripts/download_images.py --repo guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset --tag v1.0.0 --verify
```

脚本将五个压缩包下载至 `.dataset_downloads/`，核对各压缩包的文件大小和SHA-256，随后把 `images/` 内的图像解压至仓库根目录。带 `--verify` 参数时还会逐一核查1,447张影像与1,447个标注文件的SHA-256。已下载并校验通过的压缩包和已正确解压的图像可以重复利用。在Windows系统中，必要时用 `py -3` 替代 `python`。

### 方法二：手动或离线下载

从 [v1.0.0 图像发布页面](https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/releases/tag/v1.0.0) 下载五个ZIP压缩包，并使用 v1.0.1 仓库版本中的标注和配置。每个压缩包内已包含 `images/` 目录，全部解压到仓库根目录，最终路径应类似 `images/Steel_0001.JPG`。也可将五个ZIP集中放入同一目录，再执行以下命令完成离线校验及解压。

```sh
python scripts/download_images.py --local-only --archives-dir "压缩包所在目录" --verify
```

如已手动解压完毕，可以执行 `python scripts/download_images.py --verify-only` 仅检查现有图像和标注文件，无需再次下载。

## 图像与标注说明

发布图像保留原始相机文件的主图JPEG编码数据，无需重新编码像素。已去除EXIF、GPS、XMP等非必要元数据，且不包含原始MPO容器中的次级图像。

公开标注集仅包含 `corrosion`（ID 0）一个类别，表示可见表面锈蚀。4,755个标注框的原始类别ID及坐标均保持不变。

为使公开标注范围与历史类别0评价一致，v1.0.1 将 `Steel_0001.txt` 中六条采用其他类别编码的记录排除于公开标注集。对应图像仍保留在原固定训练集，标注文件为空。其余1,446份标注文件与原始标注逐字节一致。[v1.0.0 标注快照](https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/tree/v1.0.0) 继续保留，以供复现历史数据。图像压缩包和数据划分保持不变。

非空标注行遵循YOLO检测框格式 `class_id center_x center_y width height`，坐标以图像尺寸归一化。v1.0.1 共有274个空标注文件。无对应标注的 `Steel_0500.JPG` 未纳入原实验，也不在本发布版本中。少量坐标最多约有0.001125像素的边界舍入误差，保持原坐标以对应原始实验。

## 固定数据划分及训练规模

| 划分 | 图像数 | 锈蚀框数 | 空标注文件数 |
|---|---:|---:|---:|
| 训练集 | 1,159 | 3,745 | 220 |
| 验证集 | 144 | 509 | 27 |
| 测试集 | 144 | 501 | 27 |
| **合计** | **1,447** | **4,755** | **274** |

训练、验证和测试影像标识互不重叠，数据划分属于单栋建筑的图像层面划分。`fixed_split_manifest.csv` 记录各图像的实际固定划分和锈蚀标注框数量。

`splits/budgets/` 提供100、200、400、800张和完整1,159张的原图列表。四个缩减规模各有随机种子0–4的真实实验列表。同一种子下的缩减训练集具有嵌套关系，且均来自固定训练集；验证和测试集始终保持相同。

## 数据解压后的目录结构

```text
数据集目录/
├── images/                    # 从 Release 解压的1,447张JPEG图片
├── labels/                    # 1,447个同名YOLO标注文件
├── classes.txt
├── class_mapping.csv
├── fixed_split_manifest.csv
├── train.txt / val.txt / test.txt
├── data.yaml
├── splits/budgets/            # 实际训练规模图像列表
├── scripts/download_images.py
├── asset_manifest.csv         # 5个ZIP的大小和SHA-256
├── file_checksums.csv         # 逐图像和逐标注文件SHA-256
├── image_sanitization_audit.csv
├── release_integrity.json
├── LICENSE.md
├── README.md
└── README_CN.md
```

YOLO训练时请传入此目录中 `data.yaml` 的绝对路径。如所用版本需要显式指定根目录，可在本地YAML副本中设置 `path: <数据集绝对路径>`。采用缩减训练规模时，将YAML的 `train` 字段指向所需的 `splits/budgets/D*_seed*.txt` 列表。v1.0.1 的配置定义单一锈蚀类别。

## 完整性核查

`release_integrity.json` 记录了发布副本的完整性核查结果，包括原始主图JPEG编码数据及 v1.0.1 标注文件的字节校验，其中记录了一个发生变更的标注文件。对26张分布式抽取样本进行解码像素比对均完全一致。全部图像通过分辨率、JPEG单图像文件头及EXIF/XMP去除检查。`image_sanitization_audit.csv` 提供逐图核查结果，`file_checksums.csv` 可用于下载后核查文件。

## 数据许可与学术研究使用

本发布内容为图像、检测框标注、类别映射和实际划分信息，不包含另一套钢结构分割掩膜或模型实验输出。

本数据集采用[《UAV Facade Steel Corrosion Academic Research Dataset License 1.0》](LICENSE.md)，允许非商业学术和科研用途，包括锈蚀检测、定位及相关模型训练与评价。使用者须署名和引用。未经权利人事先书面授权，不得将数据用于商业用途、服务运营、再分发、重新托管或转授权。数据不得用于自主工程安全决策，不得尝试重新识别个人、推断非公开身份或位置，或恢复已经删除的元数据。

许可允许研究内部对数据进行缩放、抽样、裁切和增强等处理。署明来源后，可以发表非商业研究发现、汇总统计、实验评价、相关代码和模型参数，前提是这些成果不会泄露数据集内容或使其大部分内容得以重构。将数据集原图作为论文示例发表时，应事先获得书面许可。研究报告应披露对数据集的重要修改。

本许可适用于经数据权利人授权的公开发布版本。

## 数据集作者

- [Jianbo Guan](https://github.com/guanjianbo9)（第一作者）
- [Yu Xia](https://github.com/LotusRosa)（第二作者）

## 引用方式

在科研成果中使用本数据集时，请引用数据集作者、名称、发布版本及真实发布链接。如相关论文已发表，同时引用该论文。

数据集建议引用格式如下：

```text
Guan, J., and Xia, Y. (2026). UAV imagery and bounding-box annotations for
facade steel-support corrosion. Version 1.0.1. GitHub.
https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/releases/tag/v1.0.1
```

## 联系方式

有关数据集或引用的咨询，可通过 [GitHub Issues](https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/issues) 联系作者。额外使用授权须获得数据权利人的书面许可。
