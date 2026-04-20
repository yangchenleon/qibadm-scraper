import requests
import os
import time
import random
import csv
from scraper.parser import Parser
from models import init_db, Series, Group, Product
from config import HEADERS, DB_PATH

def get_series_list():
    """获取拼装模型栏目下的所有系列"""
    url = "https://acg.78dm.net/series.html"
    print(f"正在获取系列列表: {url}")
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        series_list = Parser.parse_series_list_page(resp.text)
        print(f"成功发现 {len(series_list)} 个拼装模型系列")
        
        # 独立导出系列列表 CSV
        if not os.path.exists('data'):
            os.makedirs('data')
        with open('data/all_series_list.csv', 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Series Name', 'URL'])
            for s in series_list:
                writer.writerow([s['id'], s['name'], s['url']])
        print("系列列表已导出至: data/all_series_list.csv")
        
        return series_list
    except Exception as e:
        print(f"获取系列列表失败: {e}")
        return []

def crawl_series(series_id, session):
    # ... (保持原有的 crawl_series 逻辑不变)
    url = f"https://acg.78dm.net/ct/{series_id}.html"
    print(f"正在爬取系列: {url}")
    
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except Exception as e:
        print(f"请求失败: {e}")
        return

    result = Parser.parse_series_page(resp.text, series_id)
    if not result:
        print(f"解析失败，可能页面结构已改变或未登录")
        return
    
    # 存入数据库前，检查是否有折叠数据需要 AJAX 获取
    # 我们遍历 groups，如果发现某个 group 可能有折叠，就去请求 AJAX
    for g_info in result['groups']:
        # 检查是否需要 AJAX
        # 在 parser 中我们会记录 target_id (即子类 ID)
        if g_info.get('has_more') and g_info.get('target_id'):
            ajax_url = f"https://acg.78dm.net/ct/ajax-ctxljbdplist/{g_info['target_id']}.html"
            print(f"  - 检测到折叠数据，正在请求 AJAX: {ajax_url}")
            try:
                # 稍微延迟一下，模拟人类行为
                time.sleep(random.uniform(0.5, 1.5))
                ajax_resp = requests.get(ajax_url, headers=HEADERS, timeout=10)
                ajax_data = ajax_resp.json()
                if ajax_data.get('code') == 1:
                    # 替换产品列表为 AJAX 返回的完整列表
                    full_products = []
                    for item in ajax_data['data']:
                        link = item['link']
                        # 鲁棒的 URL 补全逻辑
                        if link.startswith('//'):
                            full_url = f"https:{link}"
                        elif link.startswith('/'):
                            full_url = f"https://acg.78dm.net{link}"
                        else:
                            full_url = link
                            
                        full_products.append({
                            "id": link.split('/')[-1].split('.')[0],
                            "name": item['name'],
                            "url": full_url
                        })
                    g_info['products'] = full_products
                    print(f"    - AJAX 获取成功，更新后产品数: {len(full_products)}")
            except Exception as e:
                print(f"    - AJAX 请求失败: {e}")

    # 存入数据库
    series = session.query(Series).filter_by(id=series_id).first()
    if series:
        session.delete(series)
        session.commit()
    
    series = Series(id=series_id, name=result['series_name'], url=url)
    session.add(series)
    
    for g_info in result['groups']:
        group = Group(name=g_info['group_name'], series=series)
        session.add(group)
        session.flush() 
        
        # 对产品列表进行 ID 去重，防止同一个 ID 出现在不同分组导致冲突
        seen_product_ids = set()
        for p_info in g_info['products']:
            if p_info['id'] in seen_product_ids:
                continue
            seen_product_ids.add(p_info['id'])
            
            product = Product(
                id=p_info['id'], 
                name=p_info['name'], 
                url=p_info['url'], 
                group=group
            )
            session.merge(product)
            
    session.commit()
    total_products = sum(len(g['products']) for g in result['groups'])
    print(f"系列 '{result['series_name']}' 爬取完成：")
    print(f"  - 分组数量: {len(result['groups'])}")
    print(f"  - 产品总数: {total_products}")

if __name__ == "__main__":
    if not os.path.exists('data'):
        os.makedirs('data')
    
    db_session = init_db(DB_PATH)
    
    # 1. 获取所有拼装模型系列
    series_to_crawl = get_series_list()
    
    # 2. 循环爬取
    for i, s_info in enumerate(series_to_crawl):
        s_id = s_info['id']
        s_name = s_info['name']
        
        # 检查数据库中是否已存在该系列（可选，如果想断点续爬）
        existing = db_session.query(Series).filter_by(id=s_id).first()
        if existing:
            print(f"[{i+1}/{len(series_to_crawl)}] 跳过已存在的系列: {s_name}")
            continue
            
        print(f"[{i+1}/{len(series_to_crawl)}] 准备爬取系列: {s_name} ({s_id})")
        crawl_series(s_id, db_session)
        
        # 系列间添加随机等待，避免高频访问被封
        wait_time = random.uniform(2.0, 5.0)
        print(f"等待 {wait_time:.2f} 秒...")
        time.sleep(wait_time)
    
    print("所有爬取任务已完成！")
