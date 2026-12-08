# Release 1.1 数据库基线

本目录是 **Releases1.1** 分支的数据库基线：表结构 + 基础数据，**不含题目、试卷、提交等业务内容**。
用于在新机器上快速拉起一套干净的环境，或在排障时还原表结构。

## 文件

| 文件 | 内容 | 生成方式 |
|---|---|---|
| `schema.sql` | 全部表结构（47 张表、359 列、索引、外键、序列） | `pg_dump --schema-only`（服务器 PG 12） |
| `base_data.sql` | 基础数据（12 张表） | `pg_dump --data-only -t ...` |

## base_data.sql 包含的表

| 表 | 说明 |
|---|---|
| `django_migrations` | 迁移记录（保证不会重复执行迁移） |
| `django_content_type` | Django 内容类型 |
| `auth_permission` | 权限项 |
| `auth_group` / `auth_group_permissions` | 权限组（当前为空） |
| `user` | 账号（含管理员，密码为 Django 哈希） |
| `user_profile` | 用户资料 |
| `options_sysoptions` | 站点配置（站名、页脚、判题机 token 等） |
| `problem_tag` | 题目标签 |
| `paper_category` | 试卷分类 |
| `article_category` | 文章分类 |
| `announcement` | 公告 |

## 不包含（按需求排除）

题目与试卷相关的全部数据，以及由它们派生的数据：

- `problem`、`problem_tags`（题目与标签关联）
- `class_paper`、`class_paper_question`、`class_paper_submission`、`class_exercise_paper`、`contest_paper`
- `submission`、`problem_solution`、`solution_*`
- `class_info`、`class_exercise`、`class_member` 等教学数据
- `brain_game_question`、`brain_game_score`、`exam`、`exam_paper`、`article` 等内容
- `/public/problem_images` 等上传文件（体积大，另存于服务器）

## 还原方法

目标库需为 PostgreSQL 12+，库名/用户与 `OnlineJudge/oj/production_settings.py` 一致。

```bash
# 1. 空库
createdb -U onlinejudge onlinejudge

# 2. 结构
psql -U onlinejudge -d onlinejudge -v ON_ERROR_STOP=1 -f schema.sql

# 3. 基础数据
psql -U onlinejudge -d onlinejudge -v ON_ERROR_STOP=1 -f base_data.sql

# 4. 校验
psql -U onlinejudge -d onlinejudge -c "\dt" | wc -l
psql -U onlinejudge -d onlinejudge -c "select count(*) from \"user\";"
```

还原后站点可正常登录（账号来自 `user` 表），题目列表为空，需要另行导入题库。

## 注意

- `options_sysoptions` 里的判题机 token、站点页脚（ICP/公安备案）是**环境相关**配置，新环境按需修改。
- `schema.sql` 由线上 PostgreSQL 12 导出，`\restrict`/`\unrestrict` 元命令已剔除，可直接被 psql 12 执行。
- 若需要连题目/试卷一起的完整数据，请用 `/root/backups/` 下的完整 `pg_dump -Fc` 备份，不要用本目录。

## 更新记录

| 日期 | 内容 |
|---|---|
| 2026-12-06 | 首次创建：结构 47 表 / 359 列 + 12 张基础表数据 |
| 2026-12-08 | 随 dev 同步到 `571915b`；重新导出基线与基础数据（新增的迁移、用户与配置变更已包含） |