"""B站视频搜索模块"""

import requests
import re
import html
from config import config


class BilibiliSearcher:
    """B站视频搜索"""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com",
    }

    def __init__(self):
        self.search_url = config.get("BILIBILI_SEARCH_URL",
                                     "https://api.bilibili.com/x/web-interface/search/type")
        self.default_page_size = config.get("BILIBILI_SEARCH_PAGE_SIZE", 15)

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
            resp = requests.get(self.search_url, params=params,
                                headers=self.HEADERS, timeout=10)
            data = resp.json()
            if data.get("code") != 0:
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
        except Exception as e:
            print(f"搜索出错: {e}")
            return []
