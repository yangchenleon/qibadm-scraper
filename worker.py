import requests
import time
import random
import argparse
from datetime import datetime
from models import init_db, Product
from config import HEADERS, DB_PATH
from scraper.detail_parser import DetailParser

def detail_worker(total_to_crawl):
    session = init_db(DB_PATH)
    
    # 按照指定的总量获取待抓取任务
    tasks = session.query(Product).filter(Product.detail_status == 0).limit(total_to_crawl).all()
    
    if not tasks:
        print("当前队列中没有待抓取的任务！")
        return False

    print(f"开始执行详情抓取任务，本次计划抓取: {len(tasks)} 条")
    
    success_count = 0
    for product in tasks:
        print(f"  - [{success_count + 1}/{len(tasks)}] 正在抓取 [{product.id}] {product.name}...")
        
        try:
            resp = requests.get(product.url, headers=HEADERS, timeout=10)
            resp.raise_for_status()
            
            details = DetailParser.parse_detail_page(resp.text)
            
            product.factory = details["factory"]
            product.series_name = details["series_name"]
            product.release_date = details["release_date"]
            product.price = details["price"]
            product.scale = details["scale"]
            product.category = details["category"]
            
            product.detail_status = 2
            product.last_crawled_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            session.commit()
            success_count += 1
            
            # 随机等待
            time.sleep(random.uniform(1.5, 4.0))
            
        except Exception as e:
            print(f"    - [错误] {product.id}: {e}")
            product.detail_status = -1
            session.commit()
            time.sleep(5)
            
    print(f"\n本次抓取任务完成，共成功更新 {success_count} 条数据。")
    return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="78DM 详情抓取执行器")
    parser.add_argument("--count", type=int, default=10, help="本次执行要抓取的产品总数 (默认: 10)")
    args = parser.parse_args()
    
    detail_worker(args.count)
