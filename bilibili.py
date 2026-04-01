"""B站视频搜索模块"""

import requests
import re
import html
import uuid
import json
from config import config


class BilibiliSearcher:
    """B站视频搜索"""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com",
        "Origin": "https://www.bilibili.com",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    def __init__(self):
        self.search_url = config.get("BILIBILI_SEARCH_URL",
                                     "https://api.bilibili.com/x/web-interface/search/type")
        self.default_page_size = config.get("BILIBILI_SEARCH_PAGE_SIZE", 15)
        self.session = self._create_session()

    def _create_session(self):
        """创建带有必要Cookie的请求会话"""
        session = requests.Session()
        session.headers.update(self.HEADERS)
        # B站API需要 buvid3 Cookie，否则可能返回非JSON
        buvid3 = uuid.uuid4().hex + uuid.uuid4().hex[:4]
        session.cookies.set("buvid3", buvid3, domain=".bilibili.com")
        session.cookies.set("buvid4", buvid3[:8], domain=".bilibili.com")
        return session

    def _safe_json(self, resp, context="请求"):
        """安全解析JSON响应"""
        try:
            return resp.json()
        except (json.JSONDecodeError, ValueError):
            print(f"{context}失败: HTTP {resp.status_code}, "
                  f"响应内容非JSON (Content-Type: {resp.headers.get('Content-Type', '?')})")
            text = resp.text[:200]
            print(f"  响应片段: {text}")
            return None

    def search(self, keyword, page=1, page_size=None):
        """
        搜索B站视频
        :param keyword: 搜索关键词
        :param page: 页码
        :param page_size: 每页数量
        :return: 视频信息列表
        """
        if page_size is None:
            page_size = self.default_page_size

        params = {
            "search_type": "video",
            "keyword": keyword,
            "page": page,
            "page_size": page_size,
        }
        try:
            resp = self.session.get(self.search_url, params=params, timeout=10)
            data = self._safe_json(resp, "搜索")
            if not data:
                return []
            if data.get("code") != 0:
                print(f"搜索API返回错误: {data.get('message', '未知')}")
                return []
            results = []
            for item in data["data"].get("result", []):
                title = html.unescape(re.sub(r'<[^>]+>', '', item.get("title", "")))
                results.append({
                    "bvid": item.get("bvid", ""),
                    "title": title,
                    "author": item.get("author", ""),
                    "duration": item.get("duration", ""),
                    "play": item.get("play", 0),
                    "pubdate": item.get("pubdate", 0),
                    "description": html.unescape(
                        re.sub(r'<[^>]+>', '', item.get("description", ""))),
                    "pic": item.get("pic", "").replace("//", "https://"),
                })
            return results
        except requests.exceptions.ConnectionError:
            print("搜索出错: 网络连接失败，请检查网络")
            return []
        except requests.exceptions.Timeout:
            print("搜索出错: 请求超时")
            return []
        except Exception as e:
            print(f"搜索出错: {e}")
            return []

    def get_stream_url(self, bvid):
        """
        获取视频流直链（用于VLC等播放器直接播放）
        :param bvid: 视频BV号
        :return: 可播放的流URL，失败返回None
        """
        try:
            # 第1步：获取 cid
            api_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
            resp = self.session.get(api_url, timeout=10)
            data = self._safe_json(resp, "获取视频信息")
            if not data:
                return None
                print(f"获取视频信息失败: {data.get('message')}")
                return None

            video_data = data["data"]
            cid = video_data["cid"]

            # 第2步：获取流地址
            # fnval=1 返回 MP4 合并流（音视频一体），兼容性最好
            playurl_api = "https://api.bilibili.com/x/player/playurl"
            params = {
                "bvid": bvid,
                "cid": cid,
                "qn": 64,       # 720P
                "fnval": 1,     # MP4格式
                "fourk": 0,
            }
            resp = self.session.get(playurl_api, params=params, timeout=10)
            play_data = self._safe_json(resp, "获取流地址")

            if play_data.get("code") != 0:
                print(f"获取流地址失败: {play_data.get('message')}")
                return None

            # 优先取 durl（合并流）
            durl = play_data["data"].get("durl")
            if durl:
                url = durl[0].get("url")
                if url:
                    return url

            # DASH格式：取最佳视频流
            dash = play_data["data"].get("dash")
            if dash and dash.get("video"):
                best_video = max(dash["video"], key=lambda x: x.get("bandwidth", 0))
                return best_video.get("baseUrl")

            print("未获取到可用流地址")
            return None
        except Exception as e:
            print(f"获取流地址出错: {e}")
            return None
