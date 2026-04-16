from bs4 import BeautifulSoup

class DetailParser:
    @staticmethod
    def parse_detail_page(html_content):
        """解析单品详情页的属性表格"""
        soup = BeautifulSoup(html_content, 'html.parser')
        details = {
            "factory": None,
            "series_name": None,
            "release_date": None,
            "price": None,
            "scale": None,
            "category": None
        }
        
        # 78dm 的详情在 class="table-header" 的 td 邻近
        table = soup.find('table', class_='table') # 或者是包含这些属性的 table
        if not table:
            # 兼容性处理：有些页面可能结构略有不同
            table = soup.find('div', class_='detail-info')
            
        if table:
            rows = table.find_all('tr')
            for row in rows:
                header = row.find('td', class_='table-header')
                if not header: continue
                
                header_text = header.get_text(strip=True)
                value_td = row.find_all('td')[1] if len(row.find_all('td')) > 1 else None
                if not value_td: continue
                
                value_text = value_td.get_text(strip=True)
                
                if "厂商" in header_text:
                    details["factory"] = value_text
                elif "系列" in header_text:
                    details["series_name"] = value_text
                elif "发售时间" in header_text:
                    details["release_date"] = value_text
                elif "价格" in header_text:
                    details["price"] = value_text
                elif "比例" in header_text:
                    details["scale"] = value_text
                elif "玩具分类" in header_text:
                    details["category"] = value_text
                    
        return details
