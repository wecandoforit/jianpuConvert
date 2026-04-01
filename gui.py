"""GUI 布局模块"""

import tkinter as tk
from tkinter import ttk
import threading
from config import config
from converter import JianpuEngine
from bilibili import BilibiliSearcher
from player import VideoPlayer


class AppGUI:
    """应用GUI，负责界面布局和事件绑定"""

    def __init__(self, root):
        self.root = root
        self.engine = JianpuEngine()
        self.searcher = BilibiliSearcher()

        self.bg_color = config.get("BG_COLOR", "#f5f5f5")
        self.font = config.get("FONT_FAMILY", "Microsoft YaHei")
        self.font_mono = config.get("FONT_MONO", "Consolas")

        self.root.title(config.get("APP_TITLE", "简谱转调器"))
        self.root.geometry(f"{config.get('APP_WIDTH', 1200)}x{config.get('APP_HEIGHT', 720)}")
        self.root.minsize(config.get("APP_MIN_WIDTH", 1000), config.get("APP_MIN_HEIGHT", 600))
        self.root.configure(bg=self.bg_color)

        self._current_bvid = None
        self._current_title = None
        self._comment_loaded = False

        self._build_ui()

    def _build_ui(self):
        bg = self.bg_color
        f = self.font

        main_pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg=bg,
                                   sashwidth=4, sashrelief=tk.FLAT)
        main_pane.pack(fill=tk.BOTH, expand=True)

        # ===== 左侧面板 =====
        left_frame = tk.Frame(main_pane, bg=bg)
        main_pane.add(left_frame, minsize=480, width=520)

        left_canvas = tk.Canvas(left_frame, bg=bg, highlightthickness=0)
        left_scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=left_canvas.yview)
        left_inner = tk.Frame(left_canvas, bg=bg)
        left_inner.bind("<Configure>", lambda e: left_canvas.configure(scrollregion=left_canvas.bbox("all")))
        left_canvas.create_window((0, 0), window=left_inner, anchor="nw")
        left_canvas.configure(yscrollcommand=left_scrollbar.set)
        left_scrollbar.pack(side="right", fill="y")
        left_canvas.pack(side="left", fill="both", expand=True)

        self._build_left_panel(left_inner, bg, f)

        # ===== 右侧面板 =====
        right_frame = tk.Frame(main_pane, bg=bg)
        main_pane.add(right_frame, minsize=450, width=680)

        self._build_right_panel(right_frame, bg, f)

    def _build_left_panel(self, parent, bg, f):
        """构建左侧简谱转调面板"""
        tk.Label(parent, text="简谱转调器", font=(f, 22, "bold"),
                 bg=bg, fg='#333').pack(pady=(15, 10))

        tone_frame = tk.Frame(parent, bg=bg)
        tone_frame.pack(pady=5, padx=20, fill='x')

        tk.Label(tone_frame, text="转换前的调", font=(f, 11),
                 bg=bg, fg='#666').grid(row=0, column=0, sticky='w')
        self.before_tone = tk.StringVar(value="C")
        ttk.Combobox(tone_frame, textvariable=self.before_tone,
                     values=self.engine.TONE_LIST, state='readonly',
                     font=(f, 11), width=10).grid(row=1, column=0, pady=3)

        tk.Label(tone_frame, text="转换后的调", font=(f, 11),
                 bg=bg, fg='#666').grid(row=0, column=1, sticky='w', padx=15)
        self.after_tone = tk.StringVar(value="D")
        ttk.Combobox(tone_frame, textvariable=self.after_tone,
                     values=self.engine.TONE_LIST, state='readonly',
                     font=(f, 11), width=10).grid(row=1, column=1, pady=3, padx=15)

        btn_frame = tk.Frame(parent, bg=bg)
        btn_frame.pack(pady=8, padx=20, anchor='w')

        tk.Button(btn_frame, text="转调", command=self._on_convert,
                  font=(f, 10), bg='#5c6bc0', fg='white',
                  relief='flat', padx=18, pady=4, cursor='hand2').pack(side='left', padx=(0, 8))
        tk.Button(btn_frame, text="升高半音", command=self._on_transpose_up,
                  font=(f, 10), bg='#e0e0e0', fg='#666',
                  relief='flat', padx=12, pady=4, cursor='hand2').pack(side='left', padx=3)
        tk.Button(btn_frame, text="降低半音", command=self._on_transpose_down,
                  font=(f, 10), bg='#e0e0e0', fg='#666',
                  relief='flat', padx=12, pady=4, cursor='hand2').pack(side='left', padx=3)

        tk.Label(parent, text="曲谱", font=(f, 12, "bold"),
                 bg=bg, fg='#333').pack(anchor='w', padx=20, pady=(8, 3))
        self.score_text = tk.Text(parent, height=5, font=(self.font_mono, 14),
                                  bg='#e8eaf6', relief='flat', padx=10, pady=8, wrap='none')
        self.score_text.pack(padx=20, pady=3, fill='x')
        self.score_text.insert('1.0', '123')

        tk.Label(parent, text="转换结果", font=(f, 12, "bold"),
                 bg=bg, fg='#333').pack(anchor='w', padx=20, pady=(8, 3))
        self.result_text = tk.Text(parent, height=5, font=(self.font_mono, 14),
                                   bg=bg, relief='flat', padx=10, pady=8, wrap='none')
        self.result_text.pack(padx=20, pady=3, fill='x')

    def _build_right_panel(self, parent, bg, f):
        """构建右侧视频搜索面板"""
        # 搜索栏
        search_frame = tk.Frame(parent, bg=bg)
        search_frame.pack(pady=(10, 2), padx=10, fill='x')

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                font=(f, 12), relief='flat', bg='white')
        search_entry.pack(side='left', fill='x', expand=True, padx=(0, 8), ipady=4)
        search_entry.bind("<Return>", lambda e: self._do_search())

        tk.Button(search_frame, text="搜索", command=self._do_search,
                  font=(f, 11), bg='#fb7299', fg='white',
                  relief='flat', padx=18, pady=4, cursor='hand2').pack(side='left')

        self.search_status = tk.StringVar(value="输入曲名搜索B站视频")
        tk.Label(parent, textvariable=self.search_status, font=(f, 9),
                 bg=bg, fg='#999').pack(pady=(0, 2))

        # 视频播放区
        self.player_frame = tk.Frame(parent, bg='#333')
        self.player_frame.pack(padx=10, pady=5, fill='both', expand=True)
        self.player = VideoPlayer(self.player_frame)

        # 底部切换区
        bottom = tk.Frame(parent, bg=bg)
        bottom.pack(padx=10, pady=(2, 8), fill='both', expand=True)

        # 标签栏
        tab_bar = tk.Frame(bottom, bg=bg)
        tab_bar.pack(fill='x')

        self.tab_video = tk.Label(tab_bar, text="搜索结果", font=(f, 11, "bold"),
                                 bg=bg, fg='#333', cursor='hand2', padx=10, pady=3)
        self.tab_video.pack(side='left')
        self.tab_video.bind("<Button-1>", lambda e: self._switch_tab("video"))

        self.tab_comment = tk.Label(tab_bar, text="评论区", font=(f, 11),
                                   bg=bg, fg='#999', cursor='hand2', padx=10, pady=3)
        self.tab_comment.pack(side='left', padx=(5, 0))
        self.tab_comment.bind("<Button-1>", lambda e: self._switch_tab("comment"))

        # 内容层
        self.content_frame = tk.Frame(bottom, bg=bg)
        self.content_frame.pack(fill='both', expand=True, pady=(3, 0))

        # 搜索结果面板
        self.video_panel = tk.Frame(self.content_frame, bg=bg)

        video_outer = tk.Frame(self.video_panel, bg=bg)
        video_outer.pack(fill='both', expand=True)
        video_canvas = tk.Canvas(video_outer, bg=bg, highlightthickness=0)
        video_sb = ttk.Scrollbar(video_outer, orient="vertical", command=video_canvas.yview)
        self.video_list_container = tk.Frame(video_canvas, bg=bg)

        self.video_list_container.bind(
            "<Configure>",
            lambda e: video_canvas.configure(scrollregion=video_canvas.bbox("all")))
        video_canvas.create_window((0, 0), window=self.video_list_container, anchor="nw")
        video_canvas.configure(yscrollcommand=video_sb.set)
        video_sb.pack(side="right", fill="y")
        video_canvas.pack(side="left", fill="both", expand=True)

        video_canvas.bind_all("<MouseWheel>",
                               lambda e: video_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
                               add="+")

        # 评论区面板（初始隐藏）
        self.comment_panel = tk.Frame(self.content_frame, bg=bg)

        comment_outer = tk.Frame(self.comment_panel, bg=bg)
        comment_outer.pack(fill='both', expand=True)
        comment_canvas = tk.Canvas(comment_outer, bg=bg, highlightthickness=0)
        comment_sb = ttk.Scrollbar(comment_outer, orient="vertical", command=comment_canvas.yview)
        self.comment_list_container = tk.Frame(comment_canvas, bg=bg)

        self.comment_list_container.bind(
            "<Configure>",
            lambda e: comment_canvas.configure(scrollregion=comment_canvas.bbox("all")))
        comment_canvas.create_window((0, 0), window=self.comment_list_container, anchor="nw")
        comment_canvas.configure(yscrollcommand=comment_sb.set)
        comment_sb.pack(side="right", fill="y")
        comment_canvas.pack(side="left", fill="both", expand=True)

        comment_canvas.bind_all("<MouseWheel>",
                                lambda e: comment_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
                                add="+")

        self.video_panel.pack(fill='both', expand=True)

    def _switch_tab(self, tab_name):
        """切换底部面板"""
        if tab_name == "comment" and not self._current_bvid:
            return

        if tab_name == "video":
            self.tab_video.configure(fg='#333', font=(self.font, 11, "bold"))
            self.tab_comment.configure(fg='#999', font=(self.font, 11))
            self.comment_panel.pack_forget()
            self.video_panel.pack(fill='both', expand=True)
        else:
            self.tab_comment.configure(fg='#333', font=(self.font, 11, "bold"))
            self.tab_video.configure(fg='#999', font=(self.font, 11))
            self.video_panel.pack_forget()
            self.comment_panel.pack(fill='both', expand=True)
            if not self._comment_loaded:
                self._load_comments()

    def _load_comments(self):
        """加载当前视频的评论区"""
        if not self._current_bvid:
            return

        self._comment_loaded = True

        # 清空旧评论
        for w in self.comment_list_container.winfo_children():
            w.destroy()

        # 显示加载中
        loading = tk.Label(self.comment_list_container, text="正在加载评论区...",
                          font=(self.font, 11), bg=self.bg_color, fg='#999')
        loading.pack(pady=20)
        self.comment_list_container.update()

        def _fetch():
            comments = self.searcher.get_comments(self._current_bvid, page_size=10)
            self.root.after(0, lambda: self._display_comments(comments, loading))

        threading.Thread(target=_fetch, daemon=True).start()

    def _display_comments(self, comments, loading_widget):
        """显示评论区"""
        if loading_widget.winfo_exists():
            loading_widget.destroy()

        if not comments:
            tk.Label(self.comment_list_container, text="暂无评论或加载失败",
                     font=(self.font, 11), bg=self.bg_color, fg='#999').pack(pady=20)
            return

        for i, c in enumerate(comments):
            item_frame = tk.Frame(self.comment_list_container, bg='white', relief='flat', bd=0)
            item_frame.pack(fill='x', pady=2, ipady=6, padx=6)

            # 用户名
            tk.Label(item_frame, text=c.get("uname", ""),
                    font=(self.font, 10, "bold"), bg='white',
                    fg='#fb7299', anchor='w').pack(anchor='w', padx=(5, 0))

            # 评论内容
            msg = c.get("message", "")
            tk.Label(item_frame, text=msg, font=(self.font, 10), bg='white',
                     fg='#333', anchor='w', wraplength=400,
                     justify='left').pack(anchor='w', padx=(5, 0), pady=(2, 0))

            # 点赞和时间
            meta_parts = []
            if c.get("like", 0):
                meta_parts.append(f"赞 {c.get('like')}")
            if c.get("time"):
                try:
                    from datetime import datetime
                    t = datetime.fromtimestamp(c["time"]).strftime("%Y-%m-%d %H:%M")
                    meta_parts.append(t)
                except Exception:
                    pass
            if meta_parts:
                tk.Label(item_frame, text="  ".join(meta_parts),
                        font=(self.font, 8), bg='white', fg='#aaa',
                        anchor='w').pack(anchor='w', padx=(5, 0))

            # 子评论
            sub_replies = c.get("replies", [])
            if sub_replies:
                sub_frame = tk.Frame(item_frame, bg='#f8f8f8')
                sub_frame.pack(fill='x', padx=(15, 0), pady=(3, 0))
                for sub in sub_replies:
                    sub_text = f"└ {sub.get('uname','')}: {sub.get('message','')}"
                    tk.Label(sub_frame, text=sub_text[:80], font=(self.font, 9),
                             bg='#f8f8f8', fg='#666', anchor='w',
                             wraplength=380).pack(anchor='w', padx=(5, 0), pady=1)

            # 悬停效果
            def _on_enter(e, frame=item_frame):
                frame.configure(bg='#fce4ec')
                for child in frame.winfo_children():
                    if child.cget('bg') == 'white':
                        child.configure(bg='#fce4ec')
                    if hasattr(child, 'children'):
                        for sc in child.winfo_children():
                            if sc.cget('bg') == '#f8f8f8':
                                sc.configure(bg='#fce4ec')
                                for ssc in sc.winfo_children():
                                    ssc.configure(bg='#fce4ec')

            def _on_leave(e, frame=item_frame):
                frame.configure(bg='white')
                for child in frame.winfo_children():
                    if hasattr(child, 'configure'):
                        try:
                            if child.cget('bg') in ('#fce4ec', 'white'):
                                child.configure(bg='white')
                            if hasattr(child, 'children'):
                                for sc in child.winfo_children():
                                    if sc.cget('bg') in ('#fce4ec', '#f8f8f8'):
                                        sc.configure(bg='#f8f8f8')
                                        for ssc in sc.winfo_children():
                                            if ssc.cget('bg') in ('#fce4ec', '#f8f8f8'):
                                                ssc.configure(bg='#f8f8f8')
                        except Exception:
                            pass

            item_frame.bind("<Enter>", _on_enter)
            item_frame.bind("<Leave>", _on_leave)

    # ===== 事件处理 =====

    def _on_convert(self):
        mode = self.engine.get_mode(self.before_tone.get(), self.after_tone.get())
        text = self.score_text.get('1.0', 'end-1c')
        result = self.engine.convert(text, mode)
        self.result_text.delete('1.0', 'end')
        self.result_text.insert('1.0', result)

    def _on_transpose_up(self):
        text = self.score_text.get('1.0', 'end-1c')
        result = self.engine.transpose_up(text)
        self.result_text.delete('1.0', 'end')
        self.result_text.insert('1.0', result)

    def _on_transpose_down(self):
        text = self.score_text.get('1.0', 'end-1c')
        result = self.engine.transpose_down(text)
        self.result_text.delete('1.0', 'end')
        self.result_text.insert('1.0', result)

    def _do_search(self):
        keyword = self.search_var.get().strip()
        if not keyword:
            return
        self.search_status.set("搜索中...")
        self._clear_video_list()

        def _search():
            results = self.searcher.search(keyword)
            self.root.after(0, lambda: self._display_results(results))

        threading.Thread(target=_search, daemon=True).start()

    def _clear_video_list(self):
        for w in self.video_list_container.winfo_children():
            w.destroy()

    @staticmethod
    def _format_play_count(count):
        if count is None:
            return ""
        count = int(count)
        if count >= 10000:
            return f"{count / 10000:.1f}万"
        return str(count)

    @staticmethod
    def _format_pubdate(timestamp):
        if not timestamp:
            return ""
        try:
            from datetime import datetime
            return datetime.fromtimestamp(int(timestamp)).strftime("%Y-%m-%d")
        except (ValueError, OSError):
            return ""

    def _display_results(self, results):
        if not results:
            self.search_status.set("未找到相关视频")
            tk.Label(self.video_list_container, text="暂无搜索结果",
                     font=(self.font, 11), bg=self.bg_color, fg='#999').pack(pady=20)
            return

        self.search_status.set(f"找到 {len(results)} 个视频")

        for i, item in enumerate(results):
            row_frame = tk.Frame(self.video_list_container, bg='white', cursor='hand2',
                                 relief='flat', bd=0)
            row_frame.pack(fill='x', pady=2, ipady=4)

            idx_label = tk.Label(row_frame, text=f"{i + 1}", font=("Consolas", 10, "bold"),
                                 bg='white', fg='#fb7299', width=3)
            idx_label.pack(side='left', padx=(8, 4))

            title_text = item["title"]
            if len(title_text) > 35:
                title_text = title_text[:35] + "..."
            title_label = tk.Label(row_frame, text=title_text, font=(self.font, 10),
                                   bg='white', fg='#333', anchor='w')
            title_label.pack(side='left', fill='x', expand=True, padx=4)

            play_str = self._format_play_count(item.get("play", 0))
            pubdate_str = self._format_pubdate(item.get("pubdate", 0))
            parts = []
            if play_str:
                parts.append(f"播放 {play_str}")
            if item.get("duration"):
                parts.append(item["duration"])
            if pubdate_str:
                parts.append(pubdate_str)
            if item.get("author"):
                parts.append(item["author"])
            meta_text = "  ".join(parts)

            meta_label = tk.Label(row_frame, text=meta_text, font=(self.font, 9),
                                  bg='white', fg='#999')
            meta_label.pack(side='left', padx=(4, 8))

            bvid = item["bvid"]
            title_full = item["title"]

            def _on_play_click(b=bvid, t=title_full):
                self._current_bvid = b
                self._current_title = t
                self._comment_loaded = False
                self.player.play(b, t, stream_getter=self.searcher.get_stream_url)
                # 如果当前在评论区，切换回视频
                self._switch_tab("video")

            for widget in [row_frame, idx_label, title_label, meta_label]:
                widget.bind("<Button-1>", lambda e, b=bvid, t=title_full: _on_play_click(b, t))

            def _on_enter(e, frame=row_frame):
                frame.configure(bg='#fce4ec')
                for child in frame.winfo_children():
                    try:
                        if child.cget('bg') == 'white':
                            child.configure(bg='#fce4ec')
                    except Exception:
                        pass

            def _on_leave(e, frame=row_frame):
                frame.configure(bg='white')
                for child in frame.winfo_children():
                    try:
                        if child.cget('bg') == '#fce4ec':
                            child.configure(bg='white')
                    except Exception:
                        pass

            row_frame.bind("<Enter>", _on_enter)
            row_frame.bind("<Leave>", _on_leave)
