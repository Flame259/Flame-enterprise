# 🔥 篝火企业数字化管理系统

一个基于 **Python、Streamlit 和 TiDB Cloud** 构建的企业基础数据管理与运营分析系统。围绕员工、部门和工作任务等业务场景，提供数据维护、统计可视化及 Excel 报表导出功能。

- **在线体验：** https://flame-enterprise-gdocy8p7ngjrqqjezn9wtr.streamlit.app/
- **GitHub：** https://github.com/Flame259/Flame-enterprise

## 📌 项目简介

系统采用 Streamlit 构建 Web 应用界面，使用 PyMySQL 连接 TiDB Cloud 数据库，通过 Pandas 整理业务数据，并使用 Plotly 展示统计图表。

系统提供访客和管理员两种使用模式：
- **访客：** 可以浏览数据驾驶舱、员工、部门、任务和报表，不允许修改业务数据。
- **管理员：** 登录后可以新增、修改和删除员工、部门及任务信息。

项目开发过程中使用 AI 编程工具辅助代码编写、功能调整与问题排查。

## ✨ 核心功能

### 1. 数据驾驶舱
- 展示员工总数、部门数量、任务总数和任务完成率。
- 使用柱状图展示各部门员工人数分布。
- 使用环形图展示任务状态分布。
- 展示最近员工记录。

### 2. 员工信息管理
- 员工信息新增、查询、修改和删除。
- 维护姓名、性别、手机号、邮箱、所属部门、职位、入职日期和员工状态。
- 手机号进行 11 位数字校验，邮箱进行格式和重复性校验。
- 必填字段及字段长度校验。
- 支持员工信息 Excel 导出。

### 3. 部门信息管理
- 部门信息新增、查询、修改和删除。
- 维护部门名称和部门描述。
- 部门名称必填及长度校验。
- 支持部门信息 Excel 导出。

### 4. 工作任务管理
- 工作任务新增、查询、修改和删除。
- 维护任务名称、描述、所属部门、负责人、优先级和任务状态。
- 支持开始日期、截止日期设置，并校验截止日期不能早于开始日期。
- 任务状态更新为“已完成”时记录完成时间。
- 支持工作任务 Excel 导出。

### 5. 数据报表中心
- 汇总员工、部门和任务数据。
- 通过表格展示业务数据。
- 支持分别导出员工、部门和任务 Excel 报表。

### 6. 权限控制与操作反馈
- 提供管理员登录和退出功能。
- 访客只读，管理员可进行业务数据维护。
- 页面操作入口和数据库写入服务层均进行管理员状态检查。
- 对常见数据库异常进行中文提示。
- 成功操作后显示提示信息。

## 🧰 技术栈

| 技术 | 使用场景 |
|---|---|
| Python | 项目主要开发语言及业务逻辑 |
| Streamlit | Web 界面、表单、导航、数据表格和交互 |
| PyMySQL | Python 与数据库连接 |
| TiDB Cloud | 云端关系型数据库 |
| Pandas | 数据整理、分组统计及表格处理 |
| Plotly Express | 数据驾驶舱图表可视化 |
| openpyxl | Excel 文件生成与导出 |
| SQL | 数据库及数据表结构设计 |
| Git / GitHub | 版本管理与代码托管 |
| Streamlit Community Cloud | Web 应用云端部署 |

## 🏗️ 项目结构

```text
Flame-enterprise/
├── app.py                 # Streamlit 应用入口、页面与交互逻辑
├── database.py            # 数据库连接配置与连接测试
├── services.py            # 数据查询及员工/部门/任务业务操作
├── validators.py          # 必填项、手机号、邮箱和日期校验
├── schema.sql             # 数据库及数据表结构
├── requirements.txt       # Python 项目依赖
├── tidb-ca.pem            # TiDB TLS CA 证书
├── .streamlit/
│   └── secrets.toml       # 本地敏感配置（自行创建，不提交 Git）
└── README.md
```

> 请勿将真实数据库账号、密码或管理员凭据提交到公开仓库。

## 🗄️ 数据库设计

数据库名称：`enterprise_management`

| 数据表 | 主要字段 | 用途 |
|---|---|---|
| `departments` | department_id、department_name、description、created_at | 部门信息 |
| `employees` | employee_id、employee_name、gender、phone、email、department_id、position、hire_date、status | 员工信息 |
| `tasks` | task_id、task_title、task_description、assigned_to、department_id、priority、task_status、start_date、due_date、completed_at | 工作任务 |

### 表关系与约束
- 一个部门可以关联多名员工和多项任务。
- 一名员工可以负责多项任务。
- 员工邮箱设置唯一约束。
- 部门和员工被删除时，相关外键字段按数据库定义置为 `NULL`。

## 🚀 本地运行

### 1. 环境准备
建议使用 Python 3.10 或更高版本，并准备 Git、数据库服务及 PyCharm 或 Visual Studio Code。

### 2. 克隆项目

```bash
git clone https://github.com/Flame259/Flame-enterprise.git
cd Flame-enterprise
```

### 3. 创建虚拟环境（推荐）

Windows：

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. 安装依赖

```bash
pip install -r requirements.txt
```

### 5. 初始化数据库

在数据库客户端中执行项目根目录下的 `schema.sql`，创建 `enterprise_management` 数据库及三张业务表。

### 6. 配置数据库连接

当前 `database.py` 从 Streamlit Secrets 读取配置，并启用 TiDB TLS 证书验证。在项目根目录创建 `.streamlit/secrets.toml`：

```toml
DB_HOST = "你的数据库主机地址"
DB_PORT = 4000
DB_USER = "你的数据库用户名"
DB_PASSWORD = "你的数据库密码"
DB_NAME = "enterprise_management"

ADMIN_USERNAME = "你的管理员账号"
ADMIN_PASSWORD = "请设置强密码"
```

将 TiDB Cloud 提供的 CA 证书放在项目根目录，文件名为 `tidb-ca.pem`。请勿将真实凭据上传至 GitHub。

### 7. 启动项目

```bash
streamlit run app.py
```

启动后，根据终端提示打开本地访问地址，通常为 `http://localhost:8501`。

## ☁️ 云端部署

项目线上版本使用 Streamlit Community Cloud 运行 Web 应用，并连接 TiDB Cloud 数据库。

1. 将项目代码推送到 GitHub。
2. 在 Streamlit Community Cloud 中选择对应仓库。
3. 将应用入口设置为 `app.py`。
4. 在应用 Secrets 中配置数据库连接信息和管理员账号。
5. 确保部署文件中包含所需的 `tidb-ca.pem` 证书。
6. 部署完成后检查数据库连接、页面展示和访客/管理员权限。

**在线体验：** https://flame-enterprise-gdocy8p7ngjrqqjezn9wtr.streamlit.app/

## 🔐 安全与配置说明

- 数据库连接信息通过 Streamlit Secrets 管理，不应硬编码在公开代码中。
- TiDB 数据库连接启用 CA 证书验证及服务器身份验证。
- 管理员账号和密码通过 Secrets 配置。
- 管理员登录使用 `hmac.compare_digest` 比较输入凭据。
- 数据写入统一经过 `execute_write()`，该入口检查当前 Streamlit 会话的管理员状态。
- `.streamlit/secrets.toml` 应加入 `.gitignore`，不要上传真实凭据。
- 当前权限控制主要在应用层实现。正式生产环境建议进一步使用数据库最小权限账号、收紧网络访问白名单并定期轮换凭据。

## 🧪 当前版本范围

当前版本实现企业基础数据管理、统计展示、Excel 导出、应用层管理员权限控制和云端部署。

以下能力不属于当前版本已实现功能：
- 企业统一身份认证或完整多用户账号体系。
- 细粒度角色权限与操作审计日志。
- 自动化消息通知和审批工作流。
- 多租户隔离。
- AI 决策或预测分析。

## 🛠️ 后续改进方向

- 增加操作日志和数据变更记录。
- 完善用户认证及角色权限体系。
- 优化数据库查询与页面缓存。
- 增加数据筛选、搜索和统计维度。
- 完善自动化测试及异常监控。
- 根据业务需求扩展审批、通知等协同功能。

## 👨‍💻 项目实践

本项目围绕企业员工、部门和工作任务管理场景开展需求梳理与功能设计。开发过程中借助 AI 编程工具辅助代码编写、调试和问题排查，并完成项目整合、数据库连接、权限功能验证及云端部署实践。

**项目作者：** Flame259

**项目仓库：** https://github.com/Flame259/Flame-enterprise

如果本项目对你有帮助，欢迎 Star ⭐
