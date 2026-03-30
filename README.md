# Emotion Dashboard

一个基于 Streamlit 的情绪细节分析台，当前聚焦 8 个关键指标的历史观察、单日拆解和样本下钻。

## 当前数据结构

现在的看板使用两层数据：

- `dashboard_indicator_history.csv`
  - 预计算好的 8 个关键指标日度历史
  - 总览页和单指标研究页默认读取这份文件
- `dashboard_stock_evidence.csv`
  - 轻量下钻明细
  - 只保留 8 个关键指标下钻真正会用到的样本和字段
  - 当日详情页用于样本展开

这两份文件都已经放在仓库内的 `data/` 目录，适合直接部署到 Streamlit Community Cloud。

## 安装

```bash
cd emotion_dashboard
pip install -r requirements.txt
```

## 运行

```bash
streamlit run app.py
```

或直接运行：

```bash
python run_dashboard.py
```

## 默认数据文件

默认读取：

- `./data/dashboard_indicator_history.csv`
- `./data/dashboard_stock_evidence.csv`

如果你后面替换成新的数据，也可以在左侧 sidebar 里修改路径。

## 如何重新生成部署数据

### 1. 生成关键指标历史

```bash
python scripts/build_indicator_history.py \
  --source ../src/sentiment_analysis/jobs/outputs/emotion/stock_emotion_features.csv \
  --output ./data/dashboard_indicator_history.csv
```

### 2. 生成轻量下钻明细

```bash
python scripts/build_stock_evidence.py \
  --source ../src/sentiment_analysis/jobs/outputs/emotion/stock_emotion_features.csv \
  --output ./data/dashboard_stock_evidence.csv
```

## 关键指标历史文件格式

`dashboard_indicator_history.csv` 需要包含：

- `date`
- `indicator_id`
- `indicator_name`
- `display_value`
- `formula`
- `description`
- `sample_count`
- `value`

## 轻量下钻明细说明

`dashboard_stock_evidence.csv` 是为部署准备的轻量文件，只保留这些下钻场景会用到的样本：

- 当日触板股票
- 昨日涨停股
- 昨日跌停股
- 连板高度大于等于 2 的股票

因此它比原始全量 `stock_emotion_features.csv` 小很多，更适合上云。

## 上线建议

最省事的部署方式：

1. 把 `emotion_dashboard/` 推到 GitHub
2. 在 Streamlit Community Cloud 选择这个仓库
3. 主文件填写 `emotion_dashboard/app.py`
4. Python 依赖使用仓库里的 `requirements.txt`

这样上线后就不再依赖你本机 `E:` 盘路径。

## 常见问题

### 页面打开后很慢

优先确认 sidebar 里仍然在读 `dashboard_indicator_history.csv` 和 `dashboard_stock_evidence.csv` 这两份部署文件，而不是误切回本地全量 CSV。

### 股票明细不加载可以吗

可以。这样总览和单指标研究仍可用，只是当日详情里的样本下钻会不可用。

## 目录结构

```text
emotion_dashboard/
├── app.py
├── run_dashboard.py
├── requirements.txt
├── README.md
├── data/
│   ├── dashboard_indicator_history.csv
│   ├── dashboard_stock_evidence.csv
│   ├── daily_summary.csv
│   └── daily_features_long.csv
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Daily_Detail.py
│   └── 3_Feature_Explorer.py
├── scripts/
│   ├── build_indicator_history.py
│   └── build_stock_evidence.py
├── utils/
│   ├── data_loader.py
│   ├── evidence.py
│   ├── plotting.py
│   ├── state.py
│   ├── ui.py
│   └── validation.py
```
