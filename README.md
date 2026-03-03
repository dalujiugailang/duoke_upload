# 多科出库数据处理网站

这是一个基于 Flask 的在线工具，用于上传多个 CSV，自动合并并筛选指定品类，输出 Excel 文件。

## 本地运行

1. 创建并激活虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 启动服务：

```bash
python app.py
```

4. 浏览器打开：

```text
http://127.0.0.1:5001
```

## 部署到 Render（推荐）

这个项目是 Flask 动态网站，不能用 GitHub Pages（Pages 只支持静态页面）。

1. 把本项目推送到 GitHub 仓库。
2. 打开 Render：<https://render.com>
3. 选择 `New +` -> `Blueprint`（或 `Web Service`）
4. 连接你的 GitHub 仓库。
5. Render 会自动读取 `render.yaml` 并部署。
6. 部署完成后会得到 `https://xxxx.onrender.com` 的在线地址。

## 关键文件

- `app.py`：Flask 主程序
- `templates/`：前端页面模板
- `requirements.txt`：Python 依赖
- `Procfile`：平台启动命令
- `render.yaml`：Render 自动部署配置

## 注意事项

- 云端环境磁盘是临时的，上传和输出文件仅用于当前会话下载。
- 上传文件限制 16MB。
- 必须包含列：`品类`、`物品编号`、`销售参考价`。
