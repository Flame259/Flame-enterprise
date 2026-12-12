企业数字化数据管理系统使用说明

1. 在 PyCharm 中打开 enterprise_data_management 文件夹。
2. 打开 database.py，把 password 改成你自己的 MySQL root 密码。
3. 在 SQLyog 中先备份 enterprise_management 数据库，再执行 schema.sql。
   CREATE TABLE IF NOT EXISTS 不会删除已有表和数据；它也不会自动修改旧表字段。
4. 在 PyCharm Terminal 执行：pip install -r requirements.txt
5. 启动系统：python -m streamlit run app.py
6. 浏览器访问：http://localhost:8501

操作顺序：部门管理 -> 员工管理 -> 工作任务管理 -> 数据驾驶舱 -> 数据报表导出。

注意：请勿将 database.py 中的数据库密码上传到公开代码仓库。
正式部署前还需要增加登录认证、角色权限、操作日志、备份和 HTTPS。
pip