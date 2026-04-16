import requests
from scraper.detail_parser import DetailParser
from config import HEADERS

def test_samples():
    samples = [
        {"id": "345560", "name": "独角兽高达 Ver.Ka", "url": "https://acg.78dm.net/ct/345560.html"},
        {"id": "74041", "name": "MSN-04-2 夜莺", "url": "https://acg.78dm.net/ct/74041.html"}
    ]
    
    for item in samples:
        print(f"--- 正在测试样品: {item['name']} ({item['id']}) ---")
        try:
            resp = requests.get(item['url'], headers=HEADERS, timeout=10)
            resp.raise_for_status()
            details = DetailParser.parse_detail_page(resp.text)
            for k, v in details.items():
                print(f"{k}: {v}")
        except Exception as e:
            print(f"抓取失败: {e}")
        print("\n")

if __name__ == "__main__":
    test_samples()
