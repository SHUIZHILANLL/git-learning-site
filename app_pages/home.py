import streamlit as st

st.markdown("## 👋 欢迎来到 Git & GitHub 互动课堂")

st.markdown(
    "这套课程用**可以点、可以做的互动方式**，带你从零掌握 Git 与 GitHub。"
    "学完你就能独立完成：克隆仓库、修改提交、推送拉取、分支协作、回退历史等真实操作。"
)

st.markdown(":material/terminal: 学完理论后，去「动手实验室」在模拟终端里亲手操作一遍，看着仓库状态跟着变。")

st.divider()

# Git vs GitHub 对比
st.subheader("Git 与 GitHub：一个工具，一个平台")

col1, col2 = st.columns(2, gap="medium")
with col1:
    with st.container(border=True):
        st.markdown("### :material/terminal: Git")
        st.markdown(":violet-badge[本地软件] 装在你自己电脑上的**版本控制工具**")
        st.markdown(
            "- 记录每一次改动的历史快照\n"
            "- 支持回退、分支、合并\n"
            "- 完全离线可用，无需联网"
        )
        st.caption("类比：一台给代码拍历史快照的相机")

with col2:
    with st.container(border=True):
        st.markdown("### :material/cloud: GitHub")
        st.markdown(":blue-badge[云端平台] 托管 Git 仓库的**网站服务**")
        st.markdown(
            "- 远程备份你的仓库\n"
            "- 多人协作、Pull Request、Code Review\n"
            "- Issue 追踪、Actions 自动化等生态"
        )
        st.caption("类比：一个把照片上传共享的云端相册")

st.markdown(
    "> **一句话总结**：Git 是「引擎」，GitHub 是「云端的车库」。"
    "只有 `clone / push / pull / fetch` 这几个命令需要联网和 GitHub 通信，其余命令都在本地跑。"
)

st.divider()

# 学习路线
st.subheader("🗺️ 学习路线")

steps = [
    (
        ":material/school:",
        "基础篇",
        "核心概念 + 每天必用命令",
        "先看懂「工作区 → 暂存区 → 仓库」的流转，再逐个掌握 init / clone / add / commit / push / pull / log。",
    ),
    (
        ":material/account_tree:",
        "进阶篇",
        "分支、合并、回退、PR",
        "学会用分支隔离改动，用 merge 合并，用 revert/reset 回退，看懂 .gitignore 和 PR 协作。",
    ),
    (
        ":material/terminal:",
        "动手实验室",
        "模拟终端 + 亲手操作",
        "在一个真实的迷你 Git 仓库里敲命令，看着工作区、暂存区、历史、分支跟着变化。",
    ),
    (
        ":material/menu_book:",
        "命令速查",
        "随时翻看的速查表",
        "把常用命令和参数集中在一页，忘了就回来查。",
    ),
]

for icon, title, tag, desc in steps:
    with st.container(border=True):
        st.markdown(f"{icon} **{title}** · :gray[{tag}]")
        st.caption(desc)

st.divider()
st.caption("使用顶部导航切换模块，或直接点「基础篇」开始学习")
