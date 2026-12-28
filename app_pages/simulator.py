import streamlit as st

from gitsim import GitSim

# 初始化模拟仓库与终端历史
if "sim" not in st.session_state:
    st.session_state.sim = GitSim()
    st.session_state.history = []

sim = st.session_state.sim
history = st.session_state.history

st.markdown("## 动手实验室：模拟 Git 终端")

st.markdown(
    "这是一个**真实可操作的迷你 Git 仓库**——已经预置了一个刚 clone 下来的项目"
    "（`README.md` + `app.py`，2 个提交）。在下方的终端里敲命令，观察仓库状态跟着变化。"
    "输入 `help` 查看全部支持的命令。"
)

# ---- 命令输入 ----
with st.form("terminal", clear_on_submit=True):
    cmd = st.text_input(
        "命令",
        placeholder='输入命令，例如：git status 或 echo "你好" > a.txt',
        label_visibility="collapsed",
    )
    submitted = st.form_submit_button("执行", type="primary", width="stretch", key="run_cmd")

# ---- 执行命令 ----
if submitted and cmd and cmd.strip():
    output = sim.run(cmd.strip())
    history.append((cmd.strip(), output))
    st.session_state.sim = sim
    st.session_state.history = history

# ---- 状态栏（显示最新状态）----
c1, c2, c3, c4 = st.columns(4, gap="small")
c1.metric("当前分支", sim.current_branch, border=True)
c2.metric("提交数", len(sim.commits), border=True)
c3.metric("工作区文件", len(sim.working), border=True)
c4.metric("远程仓库", "已配置" if sim.remote_url else "无", border=True)

st.divider()

# ---- 终端输出区 ----
st.subheader("终端")

if history:
    lines = []
    for c, o in history:
        lines.append(f"$ {c}")
        if o:
            lines.append(o)
    st.code("\n".join(lines), language="bash")
else:
    st.info("终端还没有输出。输入一条命令试试，比如 `git status` 或 `git log --oneline`。")

# ---- 快捷体验与重置 ----
with st.expander("不熟悉命令？点这里看几个可以试的操作", icon=":material/lightbulb:"):
    st.markdown(
        """
        **先看看现在的仓库长什么样：**
        ```
        git status
        git log --oneline
        ```

        **新建一个文件并提交：**
        ```
        echo "print('version 2')" > app.py
        git status
        git add .
        git commit -m "更新 app.py"
        git log --oneline
        ```

        **开分支、合并：**
        ```
        git switch -c feature
        touch new-feature.txt
        git add . && git commit -m "新增功能文件"
        git switch main
        git merge feature
        ```
        """
    )

if st.button("重置模拟仓库", type="secondary"):
    st.session_state.sim = GitSim()
    st.session_state.history = []
    st.rerun()
