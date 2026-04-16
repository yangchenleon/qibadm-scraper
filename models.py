from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()

class Series(Base):
    __tablename__ = 'series'
    id = Column(String, primary_key=True)  # 如 74039
    name = Column(String, nullable=False)
    url = Column(String)
    groups = relationship("Group", back_populates="series", cascade="all, delete-orphan")

class Group(Base):
    __tablename__ = 'groups'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)  # 如 "普通版"
    series_id = Column(String, ForeignKey('series.id'))
    series = relationship("Series", back_populates="groups")
    products = relationship("Product", back_populates="group", cascade="all, delete-orphan")

class Product(Base):
    __tablename__ = 'products'
    id = Column(String, primary_key=True)  # 如 74041
    name = Column(String, nullable=False)
    url = Column(String)
    group_id = Column(Integer, ForeignKey('groups.id'))
    group = relationship("Group", back_populates="products")

    # --- 详情字段 ---
    factory = Column(String)       # 厂商
    series_name = Column(String)   # 系列名（冗余存储方便查询）
    release_date = Column(String)  # 发售时间
    price = Column(String)         # 价格
    scale = Column(String)         # 比例
    category = Column(String)      # 玩具分类
    
    # --- 队列状态 ---
    # 0: pending, 2: completed, -1: failed
    detail_status = Column(Integer, default=0)
    last_crawled_at = Column(String)

def init_db(db_path="data/scraper.db"):
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()
