"""一个内存中的迷你 Git 模拟器，用于互动教学。

模拟了一个真实 Git 仓库的核心行为：工作区、暂存区、提交历史、分支、
远程（push/pull），以及文件编辑。用户像在真终端里一样敲命令，看到逼真的输出。

设计不变量：
- index（暂存区）始终是「完整的目标快照」，初始等于 head_tree；
  git add 修改它，git commit 后用新的 head_tree 重置它。
- 文件内容一律是字符串；「已删除」通过 key 不存在来表示。
"""

import difflib
import re
import shlex

# 文件在某个快照中「不存在」的标记
_MISSING = object()


class GitSim:
    def __init__(self):
        # 预置一个「刚 clone 下来的远程项目」：2 个文件、2 个提交
        self.remote_url = "https://github.com/demo/my-project.git"
        self.working = {}
        self.index = {}
        self.head_tree = {}
        self.commits = []  # 每个元素：{"hash", "msg", "parent", "tree"}
        self.branches = {}  # name -> commit hash
        self.current_branch = "main"
        self.remote_head = None  # 远程 main 指向的 commit（简化单分支远程）
        self._seq = 0

        self._seed_project()

    # ---------- 内部工具 ----------
    def _hash(self):
        """生成稳定的 7 位十六进制短 hash。"""
        self._seq += 1
        n = (self._seq * 2654435761) & 0xFFFFFFF
        return f"{n:07x}"[:7]

    def _seed_project(self):
        """预置初始项目：README + app.py，两个提交。"""
        readme = "# 我的项目\n\n这是一个演示项目，用来练习 Git 命令。\n"
        app = "print('hello world')\n"

        c1 = self._make_commit("初始提交：添加 README", None, {"README.md": readme})
        self.branches["main"] = c1
        self.commits.append({"hash": c1, "msg": "初始提交：添加 README", "parent": None,
                             "second_parent": None, "branch": "main",
                             "tree": {"README.md": readme}})

        tree2 = {"README.md": readme, "app.py": app}
        c2 = self._make_commit("添加 app.py", c1, tree2)
        self.branches["main"] = c2
        self.commits.append({"hash": c2, "msg": "添加 app.py", "parent": c1,
                             "second_parent": None, "branch": "main", "tree": tree2})

        self.head_tree = dict(tree2)
        self.index = dict(tree2)
        self.working = dict(tree2)
        self.remote_head = c2

    def _make_commit(self, msg, parent, tree):
        h = self._hash()
        # 记录 commit 元信息到列表，但这里只返回 hash，由调用方追加完整信息
        return h

    def _commit_info(self, h):
        for c in self.commits:
            if c["hash"] == h:
                return c
        return None

    def _head(self):
        return self.branches.get(self.current_branch)

    def _commit_chain(self, start):
        """返回从 start 往前追溯的 commit hash 列表（含 start）。"""
        chain = []
        cur = start
        while cur:
            chain.append(cur)
            info = self._commit_info(cur)
            if info is None:
                break
            cur = info["parent"]
        return chain

    @staticmethod
    def _changed(a, b):
        """返回 a、b 两个快照中内容不同的文件名列表（一方缺失也算差异）。"""
        keys = set(a) | set(b)
        out = []
        for k in sorted(keys):
            av = a.get(k, _MISSING)
            bv = b.get(k, _MISSING)
            if av != bv:
                out.append(k)
        return out

    # ---------- 命令分发 ----------
    def run(self, line: str) -> str:
        line = line.strip()
        if not line:
            return ""

        # 文件编辑：echo "文本" > 文件
        m = re.match(r'^echo\s+(.+?)\s*>\s*(\S+)\s*$', line)
        if m:
            text = m.group(1).strip().strip('"').strip("'")
            return self._write_file(m.group(2), text)

        try:
            parts = shlex.split(line)
        except ValueError:
            parts = line.split()
        cmd = parts[0]
        args = parts[1:]

        if cmd == "ls":
            return self._ls(args)
        if cmd == "cat":
            return self._cat(args)
        if cmd == "touch":
            return self._touch(args)
        if cmd == "rm":
            return self._rm(args)
        if cmd == "git":
            return self._git(args)
        if cmd in ("help", "?"):
            return self._help()
        return f"bash: {cmd}: command not found"

    # ---------- 文件操作 ----------
    def _ls(self, args):
        if self.working:
            return "\n".join(sorted(self.working))
        return ""

    def _cat(self, args):
        if not args:
            return "usage: cat <文件>"
        f = args[0]
        if f in self.working:
            return self.working[f].rstrip("\n")
        return f"cat: {f}: 没有这个文件"

    def _touch(self, args):
        if not args:
            return "usage: touch <文件>"
        f = args[0]
        self.working.setdefault(f, "")
        return ""

    def _rm(self, args):
        if not args:
            return "usage: rm <文件>"
        f = args[0]
        if f in self.working:
            del self.working[f]
        else:
            return f"rm: {f}: 没有这个文件"
        return ""

    def _write_file(self, f, content):
        self.working[f] = content + "\n"
        return ""

    # ---------- git 子命令 ----------
    def _git(self, args):
        if not args:
            return "usage: git <command> [<args>]"
        sub = args[0]
        rest = args[1:]
        handler = getattr(self, f"_g_{sub}", None)
        if handler is None:
            return (
                f"git: '{sub}' 不是有效的 git 命令。\n"
                "输入 help 查看本模拟器支持的命令。"
            )
        return handler(rest)

    def _g_init(self, args):
        self.__init__()
        return "已初始化空的 Git 仓库"

    def _g_status(self, args):
        head = self._head()
        lines = [f"On branch {self.current_branch}"]
        if head is None:
            lines.append("No commits yet")
        else:
            lines.append("")

        staged = self._changed(self.index, self.head_tree)
        unstaged = self._changed(self.working, self.index)
        untracked = [
            k for k in sorted(self.working)
            if k not in self.index and k not in self.head_tree
        ]

        if staged:
            lines.append("要提交的变更：")
            lines.append('  （用 "git restore --staged <文件>..." 以取消暂存）')
            for f in staged:
                kind = self._status_kind(f, self.head_tree, self.index)
                lines.append(f"\t{kind}:   {f}")
            lines.append("")

        if unstaged:
            lines.append("尚未暂存以备提交的变更：")
            lines.append('  （用 "git add <文件>..." 更新要提交的内容）')
            for f in unstaged:
                kind = self._status_kind(f, self.index, self.working)
                lines.append(f"\t{kind}:   {f}")
            lines.append("")

        if untracked:
            lines.append("未跟踪的文件：")
            lines.append('  （使用 "git add <文件>..." 以包含要提交的内容）')
            for f in untracked:
                lines.append(f"\t{f}")
            lines.append("")

        if not staged and not unstaged and not untracked:
            if head is None:
                lines.append("")
                lines.append("nothing added to commit but untracked files present")
            else:
                lines.append("nothing to commit, working tree clean")
        return "\n".join(lines)

    @staticmethod
    def _status_kind(f, old, new):
        if f in old and f not in new:
            return "已删除"
        if f not in old and f in new:
            return "新文件"
        return "修改"

    def _g_add(self, args):
        if not args:
            return "提示：本模拟器请用 git add <文件> 或 git add ."
        target = args[0]
        if target == ".":
            keys = set(self.working) | set(self.index) | set(self.head_tree)
            for f in sorted(keys):
                self._stage_one(f)
            return ""
        if target == "-A" or target == "--all":
            keys = set(self.working) | set(self.index) | set(self.head_tree)
            for f in sorted(keys):
                self._stage_one(f)
            return ""
        if target not in self.working and target not in self.index and target not in self.head_tree:
            return f"fatal: pathspec '{target}' did not match any files"
        self._stage_one(target)
        return ""

    def _stage_one(self, f):
        if f in self.working:
            self.index[f] = self.working[f]
        else:
            self.index.pop(f, None)

    def _g_commit(self, args):
        # 解析 -m "msg" 或 -m "msg1" -m "msg2"
        msgs = []
        i = 0
        while i < len(args):
            if args[i] == "-m":
                if i + 1 < len(args):
                    msgs.append(args[i + 1])
                    i += 2
                else:
                    return "error: switch `m' requires a value"
            else:
                i += 1
        if not msgs:
            return "请使用 git commit -m \"提交说明\""

        staged = self._changed(self.index, self.head_tree)
        if not staged:
            return (
                "On branch " + self.current_branch + "\n"
                "nothing to commit, working tree clean"
            )

        # 新 tree = 应用 index 相对 head_tree 的差异
        new_tree = dict(self.head_tree)
        for f in staged:
            if f in self.index:
                new_tree[f] = self.index[f]
            else:
                new_tree.pop(f, None)

        parent = self._head()
        h = self._hash()
        self.commits.append({"hash": h, "msg": msgs[0], "parent": parent,
                             "second_parent": None, "branch": self.current_branch,
                             "tree": dict(new_tree)})
        self.branches[self.current_branch] = h
        self.head_tree = dict(new_tree)
        self.index = dict(new_tree)

        count = len(staged)
        summary = f" {count} 个文件变更" if count != 1 else " 1 个文件变更"
        return f"[{self.current_branch} {h}] {msgs[0]}\n{summary}"

    def _g_log(self, args):
        oneline = "--oneline" in args
        head = self._head()
        if head is None:
            return "fatal: 你的当前分支 'main' 还没有任何提交"
        chain = self._commit_chain(head)
        out = []
        for h in chain:
            info = self._commit_info(h)
            if info is None:
                continue
            # 分支标注
            refs = [b for b, c in self.branches.items() if c == h]
            if h == head and refs:
                mark = f" ({self.current_branch})"
            else:
                mark = ""
            if oneline:
                out.append(f"{h}{mark} {info['msg']}")
            else:
                out.append(f"commit {h}{mark}")
                out.append(f"    {info['msg']}")
                out.append("")
        return "\n".join(out).rstrip()

    def _g_diff(self, args):
        staged = args and "--staged" in args or "--cached" in args
        base = self.head_tree if staged else self.index
        target = self.index if staged else self.working
        changed = self._changed(base, target)
        if not changed:
            return ""
        out = []
        for f in changed:
            old = base.get(f, _MISSING)
            new = target.get(f, _MISSING)
            if old is _MISSING and new is _MISSING:
                continue
            if old is _MISSING:
                out.append(f"diff --git a/{f} b/{f}")
                out.append("new file mode 100644")
                out.append(f"--- /dev/null")
                out.append(f"+++ b/{f}")
                for line in (new or "").splitlines():
                    out.append(f"+{line}")
            elif new is _MISSING:
                out.append(f"diff --git a/{f} b/{f}")
                out.append("deleted file mode 100644")
                out.append(f"--- a/{f}")
                out.append("+++ /dev/null")
                for line in (old or "").splitlines():
                    out.append(f"-{line}")
            else:
                out.append(f"diff --git a/{f} b/{f}")
                out.append(f"--- a/{f}")
                out.append(f"+++ b/{f}")
                diff_lines = difflib.unified_diff(
                    (old or "").splitlines(),
                    (new or "").splitlines(),
                    lineterm="",
                )
                for dl in list(diff_lines)[2:]:  # 跳过前两行 header
                    out.append(dl)
        return "\n".join(out)

    def _g_branch(self, args):
        if not args:
            lines = []
            for b in sorted(self.branches):
                mark = "*" if b == self.current_branch else " "
                lines.append(f"{mark} {b}")
            return "\n".join(lines)
        if args[0] == "-d" or args[0] == "-D":
            if len(args) < 2:
                return "fatal: branch name required"
            name = args[1]
            if name not in self.branches:
                return f"error: 分支 '{name}' 不存在。"
            if name == self.current_branch:
                return f"error: 不能删除当前所在的分支 '{name}'。"
            del self.branches[name]
            return f"已删除分支 {name}"
        # 创建分支
        name = args[0]
        if name in self.branches:
            return f"fatal: 分支 '{name}' 已存在"
        self.branches[name] = self._head()
        return ""

    def _g_switch(self, args):
        if args and args[0] == "-c":
            if len(args) < 2:
                return "fatal: 需要一个分支名"
            return self._switch_to(args[1], create=True)
        if args and args[0] == "--":
            args = args[1:]
        if not args:
            return "fatal: 需要一个分支名"
        return self._switch_to(args[0], create=False)

    def _g_checkout(self, args):
        if args and args[0] == "-b":
            if len(args) < 2:
                return "fatal: 需要一个分支名"
            return self._switch_to(args[1], create=True)
        if args and args[0] == "--" and len(args) > 1:
            # git checkout -- <file> 丢弃工作区改动
            f = args[1]
            if f in self.index:
                self.working[f] = self.index[f]
            elif f in self.head_tree:
                self.working.pop(f, None)
            else:
                return f"error: pathspec '{f}' did not match any file(s) known to git"
            return ""
        if not args:
            return "fatal: 需要一个分支名"
        return self._switch_to(args[0], create=False)

    def _switch_to(self, name, create):
        # 有未提交改动时阻止切换（教学简化）
        dirty = bool(self._changed(self.working, self.index)) or bool(
            self._changed(self.index, self.head_tree)
        )
        if dirty:
            return (
                f"error: 你有本地改动，无法切换分支。\n"
                "请先提交或丢弃改动（git checkout -- <文件>）。"
            )
        if create:
            if name in self.branches:
                return f"fatal: 分支 '{name}' 已存在"
            self.branches[name] = self._head()
        if name not in self.branches:
            return f"error: 路径 '{name}' 不匹配任何已知分支"
        self.current_branch = name
        tree = self._branch_tree(name)
        self.head_tree = dict(tree)
        self.index = dict(tree)
        self.working = dict(tree)
        return f"切换到分支 '{name}'"

    def _branch_tree(self, name):
        h = self.branches.get(name)
        if h is None:
            return {}
        info = self._commit_info(h)
        return dict(info["tree"]) if info else {}

    def _g_merge(self, args):
        if not args:
            return "fatal: 需要一个分支名"
        name = args[0]
        if name not in self.branches:
            return f"merge: {name} - 不是可合并的东西"
        if name == self.current_branch:
            return "已经是最新的。"
        # 检查是否有未提交改动
        if self._changed(self.working, self.index) or self._changed(self.index, self.head_tree):
            return "error: 请先提交或暂存你的改动，再合并。"

        other_tree = self._branch_tree(name)
        cur_tree = self.head_tree
        # 找冲突：同名文件两边内容不同
        conflicts = [
            k for k in set(cur_tree) & set(other_tree)
            if cur_tree[k] != other_tree[k]
        ]
        if conflicts:
            return (
                "自动合并失败；修正冲突，然后提交结果。\n"
                + "\n".join(f"\t冲突文件：{c}" for c in conflicts)
                + "\n提示：教学模拟中冲突无法手动解决，请用 git checkout -- <文件> 或切换分支避免。"
            )

        merged = dict(cur_tree)
        for k, v in other_tree.items():
            merged[k] = v
        parent = self._head()
        h = self._hash()
        self.commits.append({
            "hash": h, "msg": f"Merge branch '{name}'", "parent": parent,
            "second_parent": self.branches[name], "branch": self.current_branch,
            "tree": dict(merged),
        })
        self.branches[self.current_branch] = h
        self.head_tree = dict(merged)
        self.index = dict(merged)
        self.working = dict(merged)
        return f"Merge made by the 'recursive' strategy.\n{self.current_branch} {h}"

    def _g_push(self, args):
        if not self.remote_url:
            return "fatal: 没有配置远程仓库（origin）"
        head = self._head()
        if head is None:
            return "fatal: 当前分支没有任何提交可推送"
        # 简化：若远程有本地没有的提交，则拒绝
        local_chain = set(self._commit_chain(head))
        if self.remote_head and self.remote_head not in local_chain:
            return (
                "! [rejected]        main -> main (fetch first)\n"
                "error: 无法推送引用，因为远程包含你本地没有的工作。\n"
                "提示：先用 git pull 拉取远程更新。"
            )
        self.remote_head = head
        branch = self.current_branch
        return (
            f"To {self.remote_url}\n"
            f" * [new branch]      {branch} -> {branch}"
        )

    def _g_pull(self, args):
        if not self.remote_url:
            return "fatal: 没有配置远程仓库（origin）"
        head = self._head()
        if head == self.remote_head:
            return "已经是最新的。"
        # 简化：远程的提交快进到本地
        remote_info = self._commit_info(self.remote_head) if self.remote_head else None
        remote_tree = dict(remote_info["tree"]) if remote_info else {}
        self.head_tree = dict(remote_tree)
        self.index = dict(remote_tree)
        self.working = dict(remote_tree)
        if self.remote_head and head is None:
            self.branches[self.current_branch] = self.remote_head
            return "Fast-forward\n 已从远程拉取初始提交。"
        # 把远程 commit 接到本地历史
        if self.remote_head and (head is None or self.remote_head not in self._commit_chain(head)):
            self.branches[self.current_branch] = self.remote_head
        return "Fast-forward\n 已更新到远程最新版本。"

    def _g_remote(self, args):
        if args and args[0] == "-v":
            if self.remote_url:
                return f"origin\t{self.remote_url} (fetch)\norigin\t{self.remote_url} (push)"
            return ""
        return "usage: git remote -v"

    def _g_reset(self, args):
        if not args:
            return "usage: git reset [--soft|--hard] HEAD~1"
        mode = "mixed"
        target = None
        for a in args:
            if a.startswith("--"):
                mode = a[2:]
            else:
                target = a
        if target == "HEAD~1" or target == "HEAD^":
            head = self._head()
            info = self._commit_info(head)
            parent = info["parent"] if info else None
            self.branches[self.current_branch] = parent
            if parent:
                pinfo = self._commit_info(parent)
                self.head_tree = dict(pinfo["tree"]) if pinfo else {}
            else:
                self.head_tree = {}
            if mode == "hard":
                self.index = dict(self.head_tree)
                self.working = dict(self.head_tree)
            return f"HEAD 现在指向 {parent or '(空)'}"
        return f"error: 不支持的目标 '{target}'，本模拟器只支持 HEAD~1"

    # ---------- 可视化数据 ----------
    def graph_data(self):
        """返回提交图谱的 ECharts 数据：categories / nodes / links。"""
        branch_x = {}
        if "main" in self.branches:
            branch_x["main"] = 0
        side = 0
        for b in sorted(self.branches):
            if b in branch_x:
                continue
            side += 1
            sign = 1 if side % 2 == 1 else -1
            branch_x[b] = sign * ((side + 1) // 2)

        categories = [{"name": b} for b in self.branches]
        cat_idx = {b: i for i, b in enumerate(self.branches)}

        head = self._head()
        n = len(self.commits)
        nodes = []
        links = []
        for i, c in enumerate(self.commits):
            b = c.get("branch", "main")
            x = branch_x.get(b, 0) * 170
            y = (n - 1 - i) * 68
            is_head = c["hash"] == head
            refs = [bn for bn, ch in self.branches.items() if ch == c["hash"]]
            tooltip = c["hash"] + " " + c["msg"]
            if refs:
                tooltip += "（" + "、".join(refs) + "）"
            nodes.append({
                "name": c["hash"],
                "x": x,
                "y": y,
                "category": cat_idx.get(b, 0),
                "symbolSize": 34 if is_head else 22,
                "label": {
                    "show": True,
                    "formatter": c["hash"][:7],
                    "position": "right",
                    "fontSize": 11,
                },
                "tooltip": {"formatter": tooltip},
                "itemStyle": {
                    "borderWidth": 3 if is_head else 0,
                    "borderColor": "#1B1B1B",
                },
            })
            if c.get("parent"):
                links.append({"source": c["parent"], "target": c["hash"]})
            if c.get("second_parent"):
                links.append({"source": c["second_parent"], "target": c["hash"]})
        return categories, nodes, links

    def file_status(self):
        """返回三区文件状态列表：[{文件, 状态, 工作区, 暂存区, HEAD}]。"""
        all_files = set(self.working) | set(self.index) | set(self.head_tree)
        rows = []
        for f in sorted(all_files):
            in_w = f in self.working
            in_i = f in self.index
            in_h = f in self.head_tree
            if in_w and not in_i and not in_h:
                status = "未跟踪"
            elif in_i and not in_h:
                status = "新文件（已暂存）"
            elif in_i and in_h and self.index[f] != self.head_tree[f]:
                status = "已修改（已暂存）"
            elif in_w and in_i and self.working[f] != self.index[f]:
                status = "已修改（未暂存）"
            elif not in_i and in_h:
                status = "已删除（已暂存）"
            elif not in_w and in_i:
                status = "已删除（未暂存）"
            else:
                status = "干净"
            rows.append({
                "文件": f,
                "状态": status,
                "工作区": "✓" if in_w else "—",
                "暂存区": "✓" if in_i else "—",
                "HEAD": "✓" if in_h else "—",
            })
        return rows

    # ---------- 帮助 ----------
    def _help(self):
        return (
            "本模拟器支持的命令：\n"
            "  文件操作：ls / cat <文件> / touch <文件> / rm <文件> / echo \"文本\" > 文件\n"
            "  git init\n"
            "  git status\n"
            "  git add <文件> | git add .\n"
            "  git commit -m \"说明\"\n"
            "  git log [--oneline]\n"
            "  git diff [--staged]\n"
            "  git branch [名字] [-d 名字]\n"
            "  git switch -c <分支> | git switch <分支>\n"
            "  git checkout -b <分支> | git checkout -- <文件>\n"
            "  git merge <分支>\n"
            "  git push / git pull\n"
            "  git remote -v\n"
            "  git reset --soft|--hard HEAD~1\n"
            "输入 ? 或 help 可随时查看本帮助。"
        )
