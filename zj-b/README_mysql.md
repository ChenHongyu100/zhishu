## MySQL 作为主数据库（记录项目提问/回答）

0) 初始化库与账号（可选）

执行 `zj-item/zj-b/db/mysql_init.sql`（按需改库名/账号/密码/来源 IP），确保数据库使用 `utf8mb4`。

1) 安装依赖（需要包含 `PyMySQL`）

`pip install -r requirements.txt`

2) 在 `zj-item/zj-b/.env` 增加 MySQL 配置（不要把 root 暴露到公网；建议用专用账号）

```bash
DB_ENGINE=mysql
DB_HOST=你的MySQLIP或域名
DB_PORT=3306
DB_NAME=public_inquiry
DB_USER=你的账号
DB_PASSWORD=你的密码
```

3) 初始化表结构（会创建 `document_processor_chatrecord`、`document_processor_deepthinkrecord`、`document_processor_knowledgebase` 等表）

```bash
python manage.py migrate
```

4) 写入记录

调用接口 `POST /api/chat/`（或 `/api/chat/stream/`、`/api/llm/chat/`）成功后，会自动写入 `ChatRecord`：
- 字段：`question`、`answer`、`model`、`created_at`、`answered_at`、`user_id`/`username` 等
