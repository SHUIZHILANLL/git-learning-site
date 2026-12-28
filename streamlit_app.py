import streamlit as st

st.set_page_config(
    page_title="Git & GitHub 互动课堂",
    page_icon="🎓",
    layout="wide",
)

# 新野兽派（Neobrutalism）全局样式：粗黑边框 + 硬阴影 + 直角
st.html(
    """
    <style>
    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 2px solid currentColor !important;
        box-shadow: 5px 5px 0 currentColor;
        border-radius: 0 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] > div {
        border-radius: 0 !important;
    }
    [data-testid="stExpander"] {
        border: 2px solid currentColor;
        box-shadow: 4px 4px 0 currentColor;
        border-radius: 0 !important;
    }
    </style>
    """
)

pages = [
    st.Page(
        "app_pages/home.py",
        title="首页",
        icon=":material/home:",
        help="课程概览与学习路线：Git 与 GitHub 是什么、怎么一步步学。",
    ),
    st.Page(
        "app_pages/basics.py",
        title="基础篇",
        icon=":material/school:",
        help="Git 核心概念与每天必用的命令：init、clone、add、commit、push、pull、log。",
    ),
    st.Page(
        "app_pages/advanced.py",
        title="进阶篇",
        icon=":material/account_tree:",
        help="分支、合并、回退、.gitignore 与 Pull Request 协作流程。",
    ),
    st.Page(
        "app_pages/simulator.py",
        title="动手实验室",
        icon=":material/terminal:",
        help="一个真实可操作的迷你 Git 仓库：在模拟终端里敲命令，看着状态变化。",
    ),
    st.Page(
        "app_pages/cheatsheet.py",
        title="命令速查",
        icon=":material/menu_book:",
        help="常用 Git 命令速查表，随时回来翻看。",
    ),
]

page = st.navigation(pages, position="top")
st.title(page.title, icon=page.icon)
page.run()
