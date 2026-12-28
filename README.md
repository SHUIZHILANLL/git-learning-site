# Git & GitHub 互动课堂

一个用 [Streamlit](https://streamlit.io) 打造的互动式 Git/GitHub 教学网站，新野兽派（Neobrutalism）主题。

## 功能模块

- **首页**：Git vs GitHub 概览 + 学习路线
- **基础篇**：核心概念（工作区/暂存区/仓库流转图）+ 9 个常用命令讲解
- **进阶篇**：分支、合并、回退、`.gitignore`、Pull Request 协作（Mermaid 图）
- **动手实验室**：模拟 Git 终端 —— 一个内存里的迷你 Git 仓库，敲命令看状态实时变化
- **命令速查**：按场景分组的速查表

## 模拟终端支持的命令

`ls` / `cat` / `touch` / `rm` / `echo "文本" > 文件`，以及
`git init / status / add / commit / log / diff / branch / switch / checkout / merge / push / pull / remote / reset`。

## 运行

```bash
pip install streamlit
streamlit run streamlit_app.py
```

浏览器访问 http://localhost:8501

## 目录结构

```
streamlit_app.py          # 入口（st.navigation 多页路由）
gitsim.py                 # 迷你 Git 模拟器引擎
app_pages/                # 各页面
  home.py                 # 首页
  basics.py               # 基础篇
  advanced.py             # 进阶篇
  simulator.py            # 动手实验室（模拟终端）
  cheatsheet.py           # 命令速查
.streamlit/config.toml    # 新野兽派主题
```
