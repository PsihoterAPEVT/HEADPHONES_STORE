from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Admin(UserMixin, db.Model):
    """Администратор магазина"""
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Category(db.Model):
    """Категории товаров"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    image = db.Column(db.String(200))  # Изображение категории
    products = db.relationship('Product', backref='category', lazy=True)

class Product(db.Model):
    """Модель товара (наушники, колонки, гаджеты)"""
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Integer, nullable=False)  # Цена в рублях
    old_price = db.Column(db.Integer)  # Старая цена (для скидок)
    
    # Характеристики для наушников/техники
    specs = db.Column(db.Text)  # Храним как JSON строку
    
    # Изображения
    image_main = db.Column(db.String(200), nullable=False)
    image_1 = db.Column(db.String(200))
    image_2 = db.Column(db.String(200))
    image_3 = db.Column(db.String(200))
    
    # Связи
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    
    # Статистика
    views = db.Column(db.Integer, default=0)
    in_stock = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Product {self.name}>'

class Order(db.Model):
    """Заказы покупателей"""
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(20), unique=True, nullable=False)
    
    # Данные покупателя
    customer_name = db.Column(db.String(100), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    customer_email = db.Column(db.String(100))
    delivery_address = db.Column(db.Text, nullable=False)
    
    # Детали заказа
    items = db.Column(db.Text)  # JSON с товарами
    total_amount = db.Column(db.Integer, nullable=False)
    
    # Статус
    status = db.Column(db.String(20), default='new')  # new, processing, completed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Order {self.order_number}>'