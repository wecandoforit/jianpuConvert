"""视频播放模块"""

import tkinter as tk
from config import config


class VideoPlayer:
    """B站视频播放器，支持嵌入式播放和浏览器回退"""

    def __init__(self, parent_frame):
        self.frame = parent_frame
        self.player_url = config.get(
            "BILIBILI_PLAYER_URL",
            "https://player.bilibili.com/player.html"
        )
        self.video_url_template = config.get(
            "BILIBILI_VIDEO_URL",
            "https://www.bilibili.com/video/{bvid}"
        )
        self._setup_placeholder()

    def _setup_placeholder(self):
        """显示占位提示"""
        self.placeholder = tk.Label(
            self.frame, text="搜索并选择视频后在此播放",
            font=("Microsoft YaHei", 12), bg='#333', fg='#888'
        )
        self.placeholder.pack(expand=True)

    def play(self, bvid, title):
        """播放指定视频"""
        # 清空播放区
        if self.placeholder:
            self.placeholder.destroy()
            self.placeholder = None
        for w in self.frame.winfo_children():
            w.destroy()

        # 方案1：尝试 tkinterweb 嵌入播放
        if self._try_embed_player(bvid):
            return

        # 方案2：回退到浏览器
        self._fallback_browser(bvid, title)

    def _try_embed_player(self, bvid):
        """尝试使用 tkinterweb 嵌入B站播放器"""
        try:
            from tkinterweb import HtmlFrame
            browser = HtmlFrame(self.frame, messages_enabled=False)
            browser.pack(fill='both', expand=True)
            url = (f"{self.player_url}?isOutside=true&bvid={bvid}"
                   f"&high_quality=1&danmaku=0&autoplay=1")
            browser.load_url(url)
            return True
        except ImportError:
            print("未安装 tkinterweb，将使用浏览器打开视频")
            return False
        except Exception as e:
            print(f"嵌入播放失败: {e}")
            return False

    def _fallback_browser(self, bvid, title):
        """回退方案：在浏览器中打开"""
        tk.Label(self.frame, text=title, font=("Microsoft YaHei", 11, "bold"),
                 bg='#333', fg='white', wraplength=400, anchor='w',
                 justify='left').pack(fill='x', padx=10, pady=(15, 5))

        tk.Label(self.frame, text="点击下方按钮在浏览器中播放",
                 font=("Microsoft YaHei", 10), bg='#333', fg='#aaa').pack(pady=8)

        url = self.video_url_template.format(bvid=bvid)

        def open_in_browser():
            import webbrowser
            webbrowser.open(url)

        tk.Button(self.frame, text="在浏览器中播放", command=open_in_browser,
                  font=("Microsoft YaHei", 11), bg='#fb7299', fg='white',
                  relief='flat', padx=20, pady=6, cursor='hand2').pack(pady=5)

        tk.Label(self.frame,
                 text="提示: 安装 tkinterweb (pip install tkinterweb) 可实现应用内播放",
                 font=("Microsoft YaHei", 9), bg='#333', fg='#666').pack(pady=10)
