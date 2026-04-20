import csv
import os
from models import init_db, Series, Group, Product
from config import DB_PATH

def export_to_csv(output_path="data/export_relations.csv"):
    session = init_db(DB_PATH)
    
    # 联表查询：包含详情字段
    results = session.query(
        Series.name.label('series_name'),
        Group.name.label('group_name'),
        Product.id.label('product_id'),
        Product.name.label('product_name'),
        Product.factory,
        Product.release_date,
        Product.price,
        Product.scale,
        Product.category,
        Product.url.label('product_url')
    ).join(Group, Series.id == Group.series_id)\
     .join(Product, Group.id == Product.group_id).all()

    if not os.path.exists('data'):
        os.makedirs('data')

    with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        # 更新表头，加入详情字段
        writer.writerow([
            'ID', 'Series', 'Group', 'Product', 
            'Factory', 'Release Date', 'Price', 
            'Scale', 'Category', 'URL'
        ])
        
        for row in results:
            writer.writerow([
                row.product_id,
                row.series_name, 
                row.group_name, 
                row.product_name,
                row.factory if row.factory else "N/A",      # 如果还没爬到详情，显示 N/A
                row.release_date if row.release_date else "N/A",
                row.price if row.price else "N/A",
                row.scale if row.scale else "N/A",
                row.category if row.category else "N/A",
                row.product_url
            ])
    
    print(f"数据已成功导出至: {output_path}，包含已爬取的详情信息。")

if __name__ == "__main__":
    export_to_csv()
