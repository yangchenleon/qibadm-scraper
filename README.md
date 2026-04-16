# 78DM 拼装模型数据爬取工具 (qibadm-scraper)

本工具用于爬取 [78动漫 (78dm.net)](https://acg.78dm.net/) 资料库中“拼装模型”栏目下的全量数据，并构建“系列-分组-单品”的关系图谱。

## 1. 环境准备

本项指定使用以下 Python 环境进行调试与运行：
` /home/chen/miniconda3/envs/unibase2/bin/python `

### 安装依赖
```bash
/home/chen/miniconda3/envs/unibase2/bin/pip install requests beautifulsoup4 sqlalchemy
```

### 配置 Cookie
在项目根目录下创建 `cookie` 文件，并将登录后的浏览器 Cookie 完整粘贴进去。本工具依赖有效的 Cookie 来访问会员专享数据。

---

## 2. 核心指令与功能

项目采用“两阶段抓取”策略：先抓取关系结构，再异步抓取单品详情。

### 阶段一：抓取系列与产品关系 (Relationship Crawl)
**命令：**
```bash
/home/chen/miniconda3/envs/unibase2/bin/python main.py
```
*   **功能**：自动访问 `series.html`，识别“拼装模型”下的所有系列（如 MG, HGUC, PG 等），并解析其下的分组（如 普通版, 限定版）及产品列表。
*   **产出**：
    *   `data/scraper.db`: 存储所有关系数据。
    *   `data/all_series_list.csv`: 纯系列列表清单。
*   **增量特性**：会自动跳过数据库中已存在的系列。

### 阶段二：异步抓取单品详情 (Detail Worker)
**命令：**
```bash
/home/chen/miniconda3/envs/unibase2/bin/python worker.py
```
*   **功能**：基于数据库的任务队列执行器。它会从数据库中捞取 `detail_status=0` 的产品，访问其详情页并提取价格、发售时间、厂商等详细参数。
*   **特性**：
    *   **断点续爬**：支持随时中断，重启后会自动从未完成的任务开始。
    *   **反爬避让**：内置随机等待时间（1-3秒/请求，批次间休眠3-7秒）。
    *   **状态记录**：成功的产品状态更新为 `2`，失败为 `-1`。

### 数据导出 (Export)
**命令：**
```bash
/home/chen/miniconda3/envs/unibase2/bin/python export.py
```
*   **功能**：将数据库中的关系数据导出为 CSV 文件。
*   **产出**：`data/export_relations.csv`。

---

## 3. 辅助测试工具

### 采样测试
**命令：**
```bash
/home/chen/miniconda3/envs/unibase2/bin/python test_samples.py
```
*   **功能**：快速测试解析器对 MG 和 RE/100 两个样品的详情提取效果，用于验证 Cookie 是否有效以及页面结构是否发生变化。

---

## 4. 数据库维护 (SQL 常用指令)

使用 `sqlite3 data/scraper.db` 进入数据库：

*   **查看抓取进度**：
    `SELECT detail_status, count(*) FROM products GROUP BY detail_status;`
*   **查看某个系列的详情**：
    `SELECT name, price, release_date FROM products WHERE group_id IN (SELECT id FROM groups WHERE series_id='2328');`

## 5. 项目结构
*   `scraper/`: 核心解析逻辑。
    *   `parser.py`: 列表页解析（处理 AJAX 折叠）。
    *   `detail_parser.py`: 单品详情页解析。
*   `models.py`: SQLAlchemy 数据模型（系列、分组、产品）。
*   `config.py`: 请求头及数据库配置。
*   `data/`: 存放 SQLite 数据库及导出的 CSV 文件。
