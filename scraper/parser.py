from bs4 import BeautifulSoup
import re

class Parser:
    @staticmethod
    def parse_series_list_page(html_content):
        """解析系列列表页，提取拼装模型栏目下的所有系列"""
        soup = BeautifulSoup(html_content, 'html.parser')
        series_list = []
        
        # 找到“拼装模型”标题对应的区块
        titles = soup.find_all('h2', class_='item-title')
        target_section = None
        for title in titles:
            if "拼装模型" in title.get_text():
                target_section = title.find_parent('div', class_='item')
                break
        
        if target_section:
            links = target_section.find_all('a', class_='calendar-title')
            for link in links:
                name = link.get_text(strip=True)
                url = link.get('href')
                # 提取 ID
                match = re.search(r'/ct/(\d+)\.html', url)
                if match:
                    series_id = match.group(1)
                    series_list.append({
                        "id": series_id,
                        "name": name,
                        "url": f"https://acg.78dm.net{url}" if url.startswith('/') else url
                    })
        return series_list

    @staticmethod
    def parse_series_page(html_content, series_id):
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 1. 获取系列名称
        title_tag = soup.find('h2', class_='detail-title')
        if not title_tag:
            return None
        series_name = title_tag.get_text(strip=True)
        
        # 2. 获取所有分组
        group_data = []
        
        # 找到系列列表容器
        list_container = soup.find('div', class_='series-single-list')
        if not list_container:
            return None
            
        # 每个分组都在一个 class 包含 item 的 div 中
        items = list_container.find_all('div', class_='item', recursive=False)
        
        for item in items:
            # 提取分组名称
            version_title_div = item.find('div', class_='versions-title')
            group_name = "未知分组"
            has_more = False
            target_id = None
            
            if version_title_div:
                # 检查是否有“显示全部”按钮（折叠标志）
                more_btn = version_title_div.find('button', class_='show-more-btn')
                if more_btn and 'more' in more_btn.get('onclick', ''):
                    has_more = True
                    # 提取 AJAX ID，例如 onclick="showMorePart('more', '3178');"
                    match = re.search(r"showMorePart\('more',\s*'(\d+)'\)", more_btn.get('onclick', ''))
                    if match:
                        target_id = match.group(1)

                name_spans = version_title_div.find('p', class_='is-flex').find_all('span')
                for span in name_spans:
                    if 'line' not in span.get('class', []):
                        text = span.get_text(strip=True)
                        if text and not text.startswith('共'):
                            group_name = text
                            break
            else:
                group_name = "默认分组"
                
            # 提取该分组下的产品
            container = item.find('div', class_='single-columns')
            if container:
                products = Parser._extract_products(container)
                if products:
                    group_data.append({
                        "group_name": group_name,
                        "products": products,
                        "has_more": has_more,
                        "target_id": target_id
                    })
            
        return {
            "series_id": series_id,
            "series_name": series_name,
            "groups": group_data
        }

    @staticmethod
    def _extract_products(container):
        products = []
        product_items = container.find_all('div', class_='inner')
        for item in product_items:
            link_tag = item.find('a')
            name_tag = item.find('p')
            if link_tag and name_tag:
                p_url = link_tag.get('href', '')
                # 提取 ID，URL 格式通常是 /ct/74041.html
                match = re.search(r'/ct/(\d+)\.html', p_url)
                if match:
                    p_id = match.group(1)
                    # 鲁棒的 URL 补全逻辑
                    if p_url.startswith('//'):
                        final_url = f"https:{p_url}"
                    elif p_url.startswith('/'):
                        final_url = f"https://acg.78dm.net{p_url}"
                    elif not p_url.startswith('http'):
                        final_url = f"https://acg.78dm.net/{p_url}"
                    else:
                        final_url = p_url
                        
                    products.append({
                        "id": p_id,
                        "name": name_tag.get_text(strip=True),
                        "url": final_url
                    })
        return products
