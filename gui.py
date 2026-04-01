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

        right_canvas = tk.Canvas(right_frame, bg=bg, highlightthickness=0)
        right_scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=right_canvas.yview)
        right_inner = tk.Frame(right_canvas, bg=bg)
        right_inner.bind("<Configure>", lambda e: right_canvas.configure(scrollregion=right_canvas.bbox("all")))
        right_canvas.create_window((0, 0), window=right_inner, anchor="nw")
        right_canvas.configure(yscrollcommand=right_scrollbar.set)
        right_scrollbar.pack(side="right", fill="y")
        right_canvas.pack(side="left", fill="both", expand=True)

        self._build_right_panel(right_inner, bg, f)

    def _build_left_panel(self, parent, bg, f):
        """构建左侧简谱转调面板"""
        # 标题
        tk.Label(parent, text="简谱转调器", font=(f, 22, "bold"),
                 bg=bg, fg='#333').pack(pady=(15, 10))

        # 调式选择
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

        # 按钮区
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

        # 曲谱输入
        tk.Label(parent, text="曲谱", font=(f, 12, "bold"),
                 bg=bg, fg='#333').pack(anchor='w', padx=20, pady=(8, 3))
        self.score_text = tk.Text(parent, height=5, font=(self.font_mono, 14),
                                  bg='#e8eaf6', relief='flat', padx=10, pady=8, wrap='none')
        self.score_text.pack(padx=20, pady=3, fill='x')
        self.score_text.insert('1.0', '123')

        # 转换结果
        tk.Label(parent, text="转换结果", font=(f, 12, "bold"),
                 bg=bg, fg='#333').pack(anchor='w', padx=20, pady=(8, 3))
        self.result_text = tk.Text(parent, height=5, font=(self.font_mono, 14),
                                   bg=bg, relief='flat', padx=10, pady=8, wrap='none')
        self.result_text.pack(padx=20, pady=3, fill='x')

    def _build_right_panel(self, parent, bg, f):
        """构建右侧视频搜索面板"""
        # 搜索标题
        tk.Label(parent, text="B站视频搜索", font=(f, 22, "bold"),
                 bg=bg, fg='#333').pack(pady=(15, 10))

        # 搜索栏
        search_frame = tk.Frame(parent, bg=bg)
        search_frame.pack(pady=5, padx=20, fill='x')

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                font=(f, 12), relief='flat', bg='white')
        search_entry.pack(side='left', fill='x', expand=True, padx=12, pady=6, ipady=4)
        search_entry.bind("<Return>", lambda e: self._do_search())

        tk.Button(search_frame, text="搜索", command=self._do_search,
                  font=(f, 11), bg='#fb7299', fg='white',
                  relief='flat', padx=18, pady=6, cursor='hand2').pack(side='left', padx=(8, 0))

        self.search_status = tk.StringVar(value="输入曲名搜索B站视频")
        tk.Label(parent, textvariable=self.search_status, font=(f, 9),
                 bg=bg, fg='#999').pack(pady=(2, 5))

        # 视频播放区
        self.player_frame = tk.Frame(parent, bg='#333', height=380)
        self.player_frame.pack(padx=20, pady=5, fill='x')
        self.player_frame.pack_propagate(False)

        self.player = VideoPlayer(self.player_frame)

        # 视频列表
        list_label_frame = tk.Frame(parent, bg=bg)
        list_label_frame.pack(fill='x', padx=20, pady=(10, 3))
        tk.Label(list_label_frame, text="搜索结果", font=(f, 12, "bold"),
                 bg=bg, fg='#333').pack(side='left')

        self.video_list_container = tk.Frame(parent, bg=bg)
        self.video_list_container.pack(padx=20, pady=3, fill='both', expand=True)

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
        """格式化播放量"""
        if count is None:
            return ""
        count = int(count)
        if count >= 10000:
            return f"{count / 10000:.1f}万"
        return str(count)

    @staticmethod
    def _format_pubdate(timestamp):
        """格式化上传时间戳为可读日期"""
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
                     font=("Microsoft YaHei", 11), bg=self.bg_color, fg='#999').pack(pady=20)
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
            title_label = tk.Label(row_frame, text=title_text, font=("Microsoft YaHei", 10),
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

            meta_label = tk.Label(row_frame, text=meta_text, font=("Microsoft YaHei", 9),
                                  bg='white', fg='#999')
            meta_label.pack(side='left', padx=(4, 8))

            bvid = item["bvid"]
            title_full = item["title"]
            for widget in [row_frame, idx_label, title_label, meta_label]:
                widget.bind("<Button-1>", lambda e, b=bvid, t=title_full: self.player.play(b, t))

            def _on_enter(e, frame=row_frame):
                frame.configure(bg='#fce4ec')
                for child in frame.winfo_children():
                    child.configure(bg='#fce4ec')

            def _on_leave(e, frame=row_frame):
                frame.configure(bg='white')
                for child in frame.winfo_children():
                    child.configure(bg='white')

            row_frame.bind("<Enter>", _on_enter)
            row_frame.bind("<Leave>", _on_leave)
