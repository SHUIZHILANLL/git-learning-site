import streamlit as st

st.markdown("## 进阶篇：分支、合并、回退与协作")

st.markdown(
    "真实项目里，你不会直接在 main 上改代码。**分支**让你隔离改动、并行开发、安全试错。"
    "先看这张分支图："
)

st.mermaid_chart(
    """
    gitGraph
       commit id: "C1"
       commit id: "C2"
       branch feature
       checkout feature
       commit id: "C4"
       commit id: "C5"
       checkout main
       commit id: "C3"
       merge feature id: "C6"
    """,
    alt="Git 分支示意图：从 main 分出 feature 分支，开发完后合并回 main",
)

st.divider()

# 分支命令
st.subheader("1. 分支 branch")

branch_cmds = [
    ("git branch", "列出所有分支，当前分支前有 * 号"),
    ("git switch -c feature", "创建并切换到新分支 feature（推荐写法）"),
    ("git checkout -b feature", "同样的效果，老写法"),
    ("git switch main", "切回 main 分支"),
    ("git branch -d feature", "删除已合并的 feature 分支"),
]

with st.container(border=True):
    for cmd, desc in branch_cmds:
        st.markdown(f"`{cmd}` — :gray[{desc}]")

st.markdown(
    "> :material/lightbulb: **为什么要用分支？** 在 feature 分支上开发新功能，"
    "即使写到一半、改得乱七八糟，main 分支始终是稳定的。功能完成并测试通过后，再合并回 main。"
)

st.divider()

# 合并
st.subheader("2. 合并 merge")

st.markdown("把 feature 分支的改动合并进 main：先切回 main，再 merge。")
st.code(
    "git switch main\n"
    "git merge feature\n"
    "# 若无冲突：自动合并\n"
    "# 若同一处被同时改动：会提示冲突，需手动解决后 git add + git commit",
    language="bash",
)

st.divider()

# 回退
st.subheader("3. 回退：revert vs reset")

col1, col2 = st.columns(2, gap="medium")
with col1:
    with st.container(border=True):
        st.markdown("### :material/undo: git revert（安全）")
        st.markdown(":green-badge[推荐] 生成一个**新提交**来抵消旧的提交，历史完整保留。")
        st.code("git revert <要撤销的提交哈希>", language="bash")
        st.caption("适合：已经 push 到 GitHub 的提交，不重写历史。")

with col2:
    with st.container(border=True):
        st.markdown("### :material/dangerous: git reset（危险）")
        st.markdown(":red-badge[慎用] **移动分支指针**，直接抹掉历史，可能永久丢失提交。")
        st.code(
            "git reset --soft HEAD~1   # 撤销提交，保留改动在暂存区\n"
            "git reset --hard HEAD~1   # 撤销提交并丢弃改动（危险）",
            language="bash",
        )
        st.caption("适合：还没 push 的本地提交。--hard 会丢代码，谨慎。")

st.divider()

# .gitignore
st.subheader("4. .gitignore：忽略不该提交的文件")

st.markdown(
    "有些文件不该进版本库（编译产物、依赖目录、密钥、日志、本地配置）。"
    "在仓库根目录建一个 `.gitignore`，把它们列出来即可。"
)
st.code(
    "# 忽略依赖和构建产物\n"
    "node_modules/\n"
    "__pycache__/\n"
    "dist/\n"
    "*.log\n"
    "\n"
    "# 忽略敏感配置\n"
    ".env\n"
    "*.pem\n",
    language="gitignore",
)

st.divider()

# PR 协作
st.subheader("5. Pull Request（PR）协作流程")

st.markdown("PR 是 GitHub 协作的核心机制：改完不直接合并，而是**发起请求让别人审查**。")
st.mermaid_chart(
    """
    sequenceDiagram
        participant 你 as 你（feature 分支）
        participant GH as GitHub
        你->>GH: git push origin feature
        你->>GH: 发起 Pull Request
        GH->>GH: 自动跑 CI 测试
        GH->>GH: 队友 Code Review
        GH-->>你: 请求修改 / 通过
        GH->>GH: 合并 feature 到 main
    """,
    alt="Pull Request 协作流程时序图",
)

st.markdown(
    """
    完整流程：
    1. 切新分支 `git switch -c feature`，开发并提交
    2. `git push origin feature` 推送到 GitHub
    3. 在 GitHub 上点 **New pull request**，填写说明
    4. 队友 Review、CI 跑测试、讨论修改
    5. 通过后点 **Merge** 合并进 main，最后删除 feature 分支
    """
)

st.divider()
st.caption("进阶内容就到这里。去「动手实验室」在模拟终端里亲手试试分支与合并")
