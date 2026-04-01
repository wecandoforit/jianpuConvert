"""视频播放模块 - VLC嵌入式播放器"""

import tkinter as tk
import threading
from config import config


class VideoPlayer:
    """B站视频播放器：VLC嵌入播放 → 浏览器回退"""

    def __init__(self, parent_frame):
        self.frame = parent_frame
        self.vlc_instance = None
        self.vlc_player = None
        self.video_url_template = config.get(
            "BILIBILI_VIDEO_URL",
            "https://www.bilibili.com/video/{bvid}"
        )
        self._setup_placeholder()

    def _setup_placeholder(self):
        self.placeholder = tk.Label(
            self.frame, text="搜索并选择视频后在此播放",
            font=("Microsoft YaHei", 12), bg='#333', fg='#888'
        )
        self.placeholder.pack(expand=True)

    def play(self, bvid, title, stream_getter=None):
        """
        播放指定视频
        :param bvid: 视频BV号
        :param title: 视频标题
        :param stream_getter: callable(bvid) -> stream_url, 用于异步获取流地址
        """
        # 清理旧播放器
        self._stop_player()
        for w in self.frame.winfo_children():
            w.destroy()

        # 显示加载中
        loading = tk.Label(self.frame, text="正在获取视频流...",
                           font=("Microsoft YaHei", 12), bg='#333', fg='white')
        loading.pack(expand=True)
        self.frame.update()

        # 在子线程中获取流地址
        def _fetch_and_play():
            stream_url = None
            if stream_getter:
                stream_url = stream_getter(bvid)

            self.frame.after(0, lambda: self._on_stream_ready(
                bvid, title, stream_url, loading))

        threading.Thread(target=_fetch_and_play, daemon=True).start()

    def _on_stream_ready(self, bvid, title, stream_url, loading_widget):
        """流地址获取完毕，开始播放或回退"""
        # 清理loading
        if loading_widget.winfo_exists():
            loading_widget.destroy()

        if stream_url:
            ok, reason = self._play_with_vlc(stream_url)
            if ok:
                return
            print(f"VLC播放失败: {reason}")

        self._fallback_browser(bvid, title, stream_url)

    def _play_with_vlc(self, stream_url):
        """
        使用VLC嵌入式播放器播放视频流
        :return: (success: bool, reason: str)
        """
        try:
            import vlc
        except ImportError:
            return False, "未安装 python-vlc (pip install python-vlc)"

        try:
            self.vlc_instance = vlc.Instance("--network-caching=500", "--no-video-title-show", "--quiet")
            if not self.vlc_instance:
                return False, "VLC实例创建失败"
        except (OSError, FileNotFoundError) as e:
            return False, f"未找到VLC播放器，请先安装: {e}"
        except Exception as e:
            return False, f"VLC初始化失败: {e}"

        try:
            self.vlc_player = self.vlc_instance.media_player_new()
            media = self.vlc_instance.media_new(stream_url)
            media.add_option("http-referrer=https://www.bilibili.com")
            media.add_option("http-user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
            self.vlc_player.set_media(media)
        except Exception as e:
            self._stop_player()
            return False, f"VLC创建媒体失败: {e}"

        try:
            self.frame.update_idletasks()
            hwnd = self.frame.winfo_id()
            if not hwnd:
                self._stop_player()
                return False, "无法获取窗口句柄"
            self.vlc_player.set_hwnd(hwnd)
        except Exception as e:
            self._stop_player()
            return False, f"VLC嵌入窗口失败: {e}"

        try:
            self.vlc_player.play()
            return True, ""
        except Exception as e:
            self._stop_player()
            return False, f"VLC播放启动失败: {e}"

    def _stop_player(self):
        """停止并清理VLC播放器"""
        try:
            if self.vlc_player:
                self.vlc_player.stop()
                self.vlc_player.release()
                self.vlc_player = None
            if self.vlc_instance:
                self.vlc_instance.release()
                self.vlc_instance = None
        except Exception:
            pass

    def _fallback_browser(self, bvid, title, stream_url=None):
        """回退方案：在浏览器中打开"""
        for w in self.frame.winfo_children():
            w.destroy()

        tk.Label(self.frame, text=title, font=("Microsoft YaHei", 11, "bold"),
                 bg='#333', fg='white', wraplength=500, anchor='w',
                 justify='left').pack(fill='x', padx=10, pady=(15, 5))

        status = "未获取到视频流" if not stream_url else "应用内播放不可用"
        tk.Label(self.frame,
                 text=f"状态: {status}\n"
                      f"如需应用内播放，请安装:\n"
                      f"  1. VLC播放器 (https://www.videolan.org/)\n"
                      f"  2. python-vlc (pip install python-vlc)",
                 font=("Microsoft YaHei", 10), bg='#333', fg='#aaa',
                 justify='left').pack(padx=15, pady=8, anchor='w')

        url = self.video_url_template.format(bvid=bvid)

        def open_in_browser():
            import webbrowser
            webbrowser.open(url)

        tk.Button(self.frame, text="在浏览器中播放", command=open_in_browser,
                  font=("Microsoft YaHei", 11), bg='#fb7299', fg='white',
                  relief='flat', padx=20, pady=6, cursor='hand2').pack(pady=5)
