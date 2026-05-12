-- 初始化 MySQL 数据库/账号（可按需调整）
-- 说明：
-- 1) 不要把 root 暴露到公网；建议使用最小权限专用账号。
-- 2) 生产环境请将 % 替换为可信来源 IP 段（例如 10.% / 192.168.% / 你的固定公网 IP）。
-- 3) 本项目 Django 连接已设置 charset=utf8mb4；这里同时初始化数据库字符集/排序规则。

-- 数据库名（与 .env 的 DB_NAME 对齐）
CREATE DATABASE IF NOT EXISTS `zjjz`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

-- 账号（与 .env 的 DB_USER 对齐）
CREATE USER IF NOT EXISTS 'zjjz'@'%' IDENTIFIED BY 'CHANGE_ME_STRONG_PASSWORD';

-- 授权（最小化：仅对目标库）
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
  ON `zjjz`.*
  TO 'zjjz'@'%';

FLUSH PRIVILEGES;

