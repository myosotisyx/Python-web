# 远山手记 · Django 博客

本项目实现 Python 程序设计练习 19-1（Blog）和 19-5（Protected Blog）。访客可以查看全部文章和全文，注册用户可以发文，只有作者可以编辑自己的文章。首页默认按发布时间从早到晚排列，点击「最早优先」可切换为最新优先。

## 本地运行

验证环境为 Windows、Python 3.14.6、Django 5.2.20、SQLite 3.50.4。依赖列在 `requirements.txt` 中，数据库由迁移创建。无需外部数据集、API 密钥或单独安装数据库服务。

在 PowerShell 中执行以下命令。

```powershell
git clone https://github.com/myosotisyx/Python-web.git
cd Python-web
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

如果不方便激活虚拟环境，可跳过激活步骤，把后续的 `python` 替换成 `.\.venv\Scripts\python.exe`。macOS 或 Linux 使用 `python3 -m venv .venv` 和 `source .venv/bin/activate`，其余 Python 命令相同。

打开 [首页](http://127.0.0.1:8000/) 或 [管理后台](http://127.0.0.1:8000/admin/)。按 Ctrl+C 停止服务。完成安装后，Windows 用户也可双击 `启动博客.cmd` 启动。

## 创建示例数据

全新数据库中没有文章。用刚创建的超级用户登录管理后台，选择「博客」下的「文章」，点击「增加文章」，依次填写并保存下面两条示例。作者和发布时间均由服务端填入。

| 标题 | 正文示例 |
| --- | --- |
| 清晨六点，湖面起了雾 | 雾里传来两声船桨碰到船舷的轻响，过了一会儿，才看见一条小船慢慢划出来。 |
| 在旧书店里躲一场雨 | 翻开一本薄薄的旅行札记，里面夹着一张十几年前的火车票，终点站恰好是我的家乡。 |

本仓库不包含个人账号或本地数据库。开发配置仅供本机运行。首次启动时会在项目根目录生成已忽略的 `.django-secret-key`，也可以通过环境变量 `DJANGO_SECRET_KEY` 指定密钥。

## 项目结构

| 路径 | 作用 |
| --- | --- |
| `manage.py`、`Blog/` | 命令行入口、项目配置和根路由 |
| `blogs/models.py`、`blogs/migrations/` | 文章模型、作者外键、默认排序和数据库迁移 |
| `blogs/urls.py`、`blogs/views.py` | 列表、详情、新建和编辑视图，登录与作者检查 |
| `blogs/forms.py`、`blogs/admin.py` | 标题和正文表单、后台文章管理 |
| `accounts/` | 注册、登录、退出和账号页面 |
| `blogs/templates/`、`blogs/static/` | 页面模板、样式及本地 SVG 插图 |
| `accounts/tests.py`、`blogs/tests.py` | 账号流程、读写权限、排序及数据库查询测试 |

## 手动验收

1. 退出后台，打开首页和文章详情。访客可以阅读全文，点击「写文章」会转到登录页。
2. 注册账号 A，发布文章后点击「编辑」，记下编辑页网址。修改正文并保存，检查详情页已更新。
3. 退出账号 A，以账号 B 登录。确认能阅读 A 的文章且看不到编辑入口。直接打开刚才的编辑页应返回 HTTP 403。
4. 切回账号 A，确认文章内容仍是上次保存的版本。

## 自动化测试

在项目根目录、虚拟环境已激活时运行以下命令。测试使用独立数据库，不会改动本地文章。

```shell
python manage.py check
python manage.py test -v 2
```

共 10 项测试。跨账号编辑用例会带上读者本人的有效 CSRF 令牌提交修改，并重新读取数据库，检查标题、正文和作者是否保持不变。

单独运行以下用例，可以比较首页在 2、20、100 篇文章下的查询次数。对照组临时取消作者联查，测试同时核对两种查询方式返回的 HTML 是否逐字节一致。

```shell
python manage.py test blogs.tests.BlogTests.test_public_list_loads_authors_in_one_query
```
