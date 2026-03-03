# 多科出库网站部署教程

## 1. 准备工作

### 1.1 安装Git
- **Windows**: 访问 [Git官网](https://git-scm.com/download/win) 下载并安装
- **Mac**: 打开终端，运行 `xcode-select --install` 或从 [Git官网](https://git-scm.com/download/mac) 下载
- **Linux**: 运行 `sudo apt install git` (Ubuntu/Debian) 或 `sudo yum install git` (CentOS/RHEL)

### 1.2 创建GitHub账号
1. 访问 [GitHub官网](https://github.com)
2. 点击 "Sign up" 创建账号
3. 验证邮箱

### 1.3 创建GitHub仓库
1. 登录GitHub
2. 点击右上角 "+", 选择 "New repository"
3. 输入仓库名称（如 "duoke-chuku"）
4. 选择 "Public" 或 "Private"
5. 勾选 "Add a README file"
6. 点击 "Create repository"

## 2. 项目文件清理与检查

### 2.1 检查项目文件
确保项目文件夹中只保留以下必要文件：

```
duoke-chuku/
├── app.py              # 主应用文件
├── requirements.txt     # 依赖清单
├── Procfile            # 部署配置文件
├── render.yaml         # Render部署配置
├── .gitignore          # Git忽略文件
├── README.md           # 项目说明
└── templates/          # HTML模板
    ├── index.html      # 首页
    └── results.html    # 结果页
```

### 2.2 检查依赖文件
确保 `requirements.txt` 包含所有必要的依赖：

```
Flask
pandas
openpyxl
```

## 3. 初始化Git仓库并关联GitHub

### 3.1 初始化本地Git仓库
1. 打开终端，进入项目文件夹
2. 运行：
   ```bash
   git init
   ```

### 3.2 配置Git信息
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### 3.3 关联GitHub仓库
1. 复制GitHub仓库的HTTPS或SSH链接
2. 运行：
   ```bash
   git remote add origin https://github.com/yourusername/your-repo-name.git
   ```

## 4. 提交代码并推送到GitHub

### 4.1 添加文件到暂存区
```bash
git add .
```

### 4.2 提交代码
```bash
git commit -m "Initial commit: 多科出库网站"
```

### 4.3 推送到GitHub
```bash
git push -u origin main
```

## 5. 部署到Render.com（推荐）

### 5.1 创建Render账号
1. 访问 [Render官网](https://render.com)
2. 点击 "Sign up"
3. 使用GitHub账号登录

### 5.2 部署应用
1. 登录Render
2. 点击 "New" -> "Web Service"
3. 选择你的GitHub仓库
4. 配置部署设置：
   - **Name**: 输入应用名称
   - **Region**: 选择离你最近的区域
   - **Branch**: main
   - **Build Command**: 留空
   - **Start Command**: `gunicorn app:app`
5. 点击 "Create Web Service"

### 5.3 配置环境变量（如果需要）
1. 在Render控制台找到你的应用
2. 点击 "Environment"
3. 添加必要的环境变量

## 6. 验证部署结果

### 6.1 获取公网访问链接
1. 部署完成后，Render会提供一个公网URL
2. 例如：`https://your-app-name.onrender.com`

### 6.2 测试网站功能
1. 访问公网URL
2. 测试文件上传功能
3. 测试数据处理功能
4. 测试文件下载功能

## 7. 常见问题解决

### 7.1 部署失败
- 检查依赖是否正确安装
- 检查Procfile配置是否正确
- 查看Render日志了解具体错误

### 7.2 网站无法访问
- 检查Render应用状态
- 确保服务器正在运行
- 检查防火墙设置

### 7.3 文件上传失败
- 检查文件大小限制
- 确保上传目录权限正确

## 8. 维护与更新

### 8.1 更新代码
1. 本地修改代码
2. 提交并推送：
   ```bash
   git add .
   git commit -m "Update: 描述你的修改"
   git push
   ```
3. Render会自动重新部署

### 8.2 监控应用
- 定期查看Render控制台的应用状态
- 检查日志了解运行情况

## 9. 总结

恭喜！你已经成功将多科出库网站部署到公网。现在你可以通过Render提供的URL访问你的网站，随时随地处理出库数据。

如果遇到任何问题，请参考Render的官方文档或联系他们的支持团队。