import streamlit as st

st.markdown("## 命令速查表")

st.markdown("忘了命令随时回来查。按使用场景分组，`:gray[灰色文字]` 是命令作用。")

SECTIONS = [
    (
        "初始化与克隆",
        [
            ("git init", "把当前目录变成一个 Git 仓库"),
            ("git clone <地址>", "把远程仓库完整复制到本地"),
        ],
    ),
    (
        "日常改动与提交",
        [
            ("git status", "查看当前状态：改了啥、在哪个分支"),
            ("git add <文件>", "把改动加入暂存区（git add . 添加全部）"),
            ("git commit -m \"说明\"", "把暂存区提交到本地仓库"),
            ("git diff", "查看具体改动了哪些行"),
        ],
    ),
    (
        "查看历史",
        [
            ("git log", "列出完整提交历史"),
            ("git log --oneline --graph", "紧凑 + 分支图谱"),
            ("git show <哈希>", "查看某次提交的具体内容"),
        ],
    ),
    (
        "远程同步",
        [
            ("git push origin main", "把本地提交推送到 GitHub"),
            ("git pull origin main", "拉取远程最新改动并合并"),
            ("git fetch", "只下载远程改动，不合并"),
            ("git remote -v", "查看远程仓库地址"),
        ],
    ),
    (
        "分支与合并",
        [
            ("git branch", "列出所有分支"),
            ("git switch -c <分支>", "创建并切换到新分支"),
            ("git switch <分支>", "切换到已有分支"),
            ("git merge <分支>", "把指定分支合并到当前分支"),
            ("git branch -d <分支>", "删除已合并的分支"),
        ],
    ),
    (
        "回退与撤销",
        [
            ("git revert <哈希>", "生成新提交抵消旧提交（安全）"),
            ("git reset --soft HEAD~1", "撤销最近提交，保留改动"),
            ("git reset --hard HEAD~1", "撤销提交并丢弃改动（危险）"),
            ("git checkout -- <文件>", "丢弃某文件未暂存的改动"),
        ],
    ),
    (
        "其他实用命令",
        [
            ("git stash", "暂存当前改动，稍后 git stash pop 恢复"),
            ("git tag v1.0.0", "给提交打标签（发布版本）"),
            ("git remote add origin <地址>", "给本地仓库关联一个远程"),
        ],
    ),
]

for title, items in SECTIONS:
    st.subheader(title)
    with st.container(border=True):
        for cmd, desc in items:
            st.markdown(f"`{cmd}` — :gray[{desc}]")

st.divider()
st.caption("更多参数用法：`git <命令> --help` 查看完整帮助")
