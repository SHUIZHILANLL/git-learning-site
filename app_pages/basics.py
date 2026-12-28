import streamlit as st

st.markdown("## 基础篇：核心概念 + 每天必用的命令")

st.markdown("先记住这张流转图，Git 的一切操作都围绕它展开：")

st.mermaid_chart(
    """
    graph LR
        A["工作区<br/>Working Directory"] -->|"git add"| B["暂存区<br/>Staging Area"]
        B -->|"git commit"| C["本地仓库<br/>Local Repository"]
        C -->|"git push"| D["远程仓库<br/>GitHub"]
        D -->|"git pull"| C
        D -.->|"git clone"| A
    """,
    alt="Git 工作区、暂存区、本地仓库、远程仓库之间的流转关系",
)

st.markdown(
    "> :material/info: **记忆口诀**：改文件 → `add` 进暂存区 → `commit` 存进本地仓库 → `push` 上传到 GitHub。"
    "从 GitHub 拿东西回来则用 `clone`（首次）或 `pull`（更新）。"
)

st.divider()

st.subheader("三块区域，各司其职")

col1, col2, col3 = st.columns(3, gap="medium")
with col1:
    with st.container(border=True):
        st.markdown(":material/edit_note: **工作区**")
        st.caption("你正在编辑的文件就是工作区，改完的东西先在这里。")

with col2:
    with st.container(border=True):
        st.markdown(":material/inventory_2: **暂存区**")
        st.caption("git add 之后，改动进入暂存区，表示「准备提交」。")

with col3:
    with st.container(border=True):
        st.markdown(":material/archive: **本地仓库**")
        st.caption("git commit 之后，改动被永久记录进仓库历史。")

st.divider()

st.subheader("九个核心命令")

COMMANDS = [
    {
        "cmd": "git init",
        "title": "初始化一个仓库",
        "desc": "把当前目录变成 Git 仓库，生成一个隐藏的 `.git` 目录（存放所有版本数据）。",
        "code": "cd 我的项目\ngit init",
        "note": "一个项目通常只 init 一次，之后所有操作都在这个仓库里进行。",
    },
    {
        "cmd": "git clone <地址>",
        "title": "克隆远程仓库",
        "desc": "把 GitHub 上的仓库完整复制到本地，包含全部历史记录。",
        "code": "git clone https://github.com/用户名/仓库名.git",
        "note": "clone 会自动把远程地址存成 origin，之后直接 git push / pull 即可。",
    },
    {
        "cmd": "git status",
        "title": "查看当前状态",
        "desc": "看哪些文件改了、哪些已暂存、当前在哪个分支。是使用频率最高的命令。",
        "code": "git status\n# On branch main\n# Changes to be committed: ...\n# Changes not staged for commit: ...",
        "note": "卡住时先 git status，它会告诉你下一步该干什么。",
    },
    {
        "cmd": "git add <文件>",
        "title": "加入暂存区",
        "desc": "把改动从「工作区」放进「暂存区」，表示「这次要提交这些改动」。",
        "code": "git add README.md     # 添加单个文件\ngit add .             # 添加所有改动",
        "note": "暂存区是「准备区」，没 add 的文件不会被 commit 提交。",
    },
    {
        "cmd": "git commit -m \"说明\"",
        "title": "提交到本地仓库",
        "desc": "把暂存区的内容打包成一个历史快照（commit），并写一句说明。",
        "code": "git commit -m \"添加 README 说明文件\"",
        "note": "commit 只在本地生效，还没同步到 GitHub。说明要写清楚「做了什么」。",
    },
    {
        "cmd": "git log",
        "title": "查看提交历史",
        "desc": "列出所有提交记录，包括哈希、作者、时间、说明。",
        "code": "git log\n# 紧凑模式\ngit log --oneline --graph",
        "note": "--oneline 一行一个提交，--graph 画出分支图谱，非常好用。",
    },
    {
        "cmd": "git diff",
        "title": "查看具体改动",
        "desc": "对比文件到底改了哪些行（绿色是新增，红色是删除）。",
        "code": "git diff              # 工作区 vs 暂存区\ngit diff --staged     # 暂存区 vs 已提交",
        "note": "commit 前先 git diff 检查一遍，避免提交了不想提交的东西。",
    },
    {
        "cmd": "git push",
        "title": "推送到远程",
        "desc": "把本地提交同步到 GitHub，让远程仓库也拥有这些改动。",
        "code": "git push origin main",
        "note": "首次推送常用 -u 建立关联：git push -u origin main。",
    },
    {
        "cmd": "git pull",
        "title": "从远程拉取",
        "desc": "把 GitHub 上别人的最新改动拉到本地，并自动合并。",
        "code": "git pull origin main",
        "note": "开始干活前先 pull 一次，避免和别人的改动冲突。",
    },
]

for item in COMMANDS:
    with st.expander(f"{item['cmd']} — {item['title']}", icon=":material/terminal:"):
        st.markdown(item["desc"])
        st.code(item["code"], language="bash")
        st.markdown(f":material/lightbulb: **要点**：{item['note']}")

st.divider()
st.caption("掌握这九个命令，你就已经能完成日常 90% 的 Git 操作。下一步去「进阶篇」学习分支协作")
