import os

# 读取 Cookie
def get_cookie():
    cookie_path = os.path.join(os.path.dirname(__file__), 'cookie')
    if os.path.exists(cookie_path):
        with open(cookie_path, 'r') as f:
            return f.read().strip()
    return ""

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Cookie": get_cookie()
}

DB_PATH = "data/scraper.db"
BASE_URL = "https://acg.78dm.net"
