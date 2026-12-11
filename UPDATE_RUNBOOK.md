# 上下游利润仪表板 · 更新运行手册

## macOS 更新入口

在本仓库运行 `./update.command`（首次运行先执行 `chmod +x update.command`）。脚本依次重建数据、渲染页面、校验 34 个指标，然后只提交发布所需文件并推送 `main`。数据源默认是 `/Users/AAA东方嘉信/备份数据/上下游利润.xlsx`；可用 `RUBBER_PROFIT_SOURCE` 环境变量覆盖。

macOS 没有 Windows Excel COM；构建读取源表中已保存的计算值，不会刷新外部链接。页面会明确显示这一状态。源表更新后，先在 Excel 中完成外链刷新并保存，再运行更新入口。若所需 Python 依赖不在 Codex 内置运行时中，请安装 `pandas`、`numpy`、`openpyxl`。

现货估值读取与利润源表同目录的 `橡胶基差和价差.xlsx`。异地存放时可设置 `RUBBER_SPOT_SOURCE`。先保存「钢炼调用-泰混现货」和同工作簿内的配套行情。以最新有效泰混报价日为准，近月选当月「泰混 n 月」，远月为当月加三且美元报价取 AA 列。配套汇率、全乳、01／05 合约对照及「wind调用」分月曲线均按该报价日匹配。

以下 Windows 步骤保留供原 Windows 环境使用。

> 适用场景：`D:\AAA东方嘉信\备份数据\上下游利润.xlsx` 有新数据后，重新生成页面并发布到公网。

---

## 一、最短路径（一条命令）

```powershell
cd c:/Users/Lenovo/WorkBuddy/20261021112446
$env:PYTHONIOENCODING="utf-8"
& "D:\Program Files\Python312\python.exe" deploy.py
```

`deploy.py` 内部依次执行 4 步，任一步失败即中止：

| 步骤 | 动作 | 产出 |
|---|---|---|
| 1/4 | `build_site.py`：刷新 Excel → 算统计/季节性/联动/相关矩阵 | `site_data.json` |
| 2/4 | `render_html.py`：渲染自包含页面 | `上下游利润_年度季节性图表.html` |
| 3/4 | `verify_consistency.py`：Excel ↔ JSON 逐项比对 | 校验结果（不一致项数） |
| 4/4 | `git add/commit/push` | 触发 GitHub Actions 发布 Pages |

**判定标准**：出现 `>>> 校验结果：0 不一致 / 34 项` 且 `[DONE] 部署流程完成` 即成功；1–2 分钟后公网生效。

公网地址：https://hupeini7-crypto.github.io/rubber-profit-dashboard/

---

## 二、分步执行（出问题时排查用）

```powershell
cd c:/Users/Lenovo/WorkBuddy/20261021112446
$env:PYTHONIOENCODING="utf-8"
& "D:\Program Files\Python312\python.exe" build_site.py            # 必须看到 OK
& "D:\Program Files\Python312\python.exe" render_html.py           # 必须看到 HTML written
& "D:\Program Files\Python312\python.exe" verify_consistency.py    # 必须 0 不一致
& "D:\Program Files\Python312\python.exe" deploy.py                # 仅在确认无误后发布
```

> `$env:PYTHONIOENCODING="utf-8"` 不能省：`verify_consistency.py` 输出含 `↔` 等字符，GBK 控制台会抛 `UnicodeEncodeError`。

---

## 三、本地预览（不发公网）

```powershell
& "D:\Program Files\Python312\python.exe" launch3.py
# 浏览器打开 http://127.0.0.1:8910/上下游利润_年度季节性图表.html
```

> 8901 / 8899 端口是历史残留的错误服务，不要用。

---

## 四、build_site.py 关键自检输出（每次核对这几行）

```
REFRESH source_used: ... success: True        ← Excel 刷新是否成功
core profits: 10 [...]                        ← 必须是 10 个核心指标
asof_daily 2026-11-24 asof_weekly 2026-11-20  ← 日度/周度截至日期
EXCL counts: {'半钢轮胎：产能利用率：中国': 7}  ← 异常值排除数
linkage pairs: 21 | groups: {'structural': 9, 'nr': 12}
market_divergence items: 12
segments indicators: {'上游': 10, '中游': 7, '下游': 17}
payload size KB: 4233.0
OK
```

---

## 五、常见故障与处置

| 现象 | 原因 | 处置 |
|---|---|---|
| `KeyError: 'xxx'` | 源表表头又改名（历次已改过 3 回） | 打印各 sheet 首行列名，比对 META/DRIVERS/LINK_PAIRS 名称；`keyname()` 已剥离全角括号后缀，通常只需改基础名 |
| `UnicodeEncodeError` | 控制台 GBK | 加 `$env:PYTHONIOENCODING="utf-8"` |
| 校验不一致 >0 | 数据/逻辑异常 | **不要发布**，先查该指标源数据与计算口径 |
| `git push` 超时/失败 | 代理端口变了 | 更新仓库级 `git config http.proxy/https.proxy`（当前 `http://127.0.0.1:7897`） |
| 公网 404 | 缺 `index.html` 入口 | 确认 `index.html` 在仓库中（deploy.py 会自动生成，勿被 .gitignore 排除） |
| 半钢产能利用率出现 >100% | 源数据录入异常 | 已内置规则：取值 0–100%，超出者从统计与图表显式排除并在页面标注，不静默删除 |

---

## 六、硬性口径约束（改动脚本时不可破坏）

1. 缺失不填 0、不插值；周/月聚合必须同时给出有效观测数与样本量。
2. 相关性、领先滞后只用真实匹配样本，标注 n 与统计周期；一律声明 ≠ 因果。
3. 结论区分事实 / 推测；不据利润变化直接预测 RU / NR 涨跌。
4. 轮胎利润（全钢/半钢）保留"口径待确认"提示，不作实际经营利润引用。
5. 页头分显「日度截至」与「周度(经营)截至」，不用单一日期掩盖两种频率。
6. 临时脚本以 `_` 开头或用完即删（deploy 用 `git add -A`，会被误提交）。
