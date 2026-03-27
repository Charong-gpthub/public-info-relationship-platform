# Scripts

当前目录用于放置项目级脚本。

## 已落地脚本

- `init_app.py`
  - 初始化首批数据库 schema
  - 写入最小默认字典
  - 创建默认项目壳
- `import_truth_samples.py`
  - 导入浙江真值样本基础记录
  - 当前覆盖样本来源、标准项、任职事实
  - 支持单样本或按 manifest 导入

## 当前命令

- `python scripts/init_app.py`
- `python scripts/import_truth_samples.py --sample-id ZJ-M-01`
