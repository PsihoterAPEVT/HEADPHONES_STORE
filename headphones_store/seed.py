#!/usr/bin/env python
from app import app
from models import db, Category, Product

with app.app_context():
    # Создание категорий, если их нет
    if Category.query.count() == 0:
        categories = [
            {'name': 'Наушники', 'slug': 'headphones', 'image': 'cat_headphones.jpg'},
            {'name': 'Колонки', 'slug': 'speakers', 'image': 'cat_speakers.jpg'},
            {'name': 'Гарнитуры', 'slug': 'headsets', 'image': 'cat_headsets.jpg'},
            {'name': 'Аксессуары', 'slug': 'accessories', 'image': 'cat_accessories.jpg'},
        ]
        for cat in categories:
            category = Category(**cat)
            db.session.add(category)
        db.session.commit()
        print("✅ Категории созданы")
    
    # Создание тестовых товаров
    if Product.query.count() == 0:
        category = Category.query.filter_by(slug='headphones').first()
        if category:
            products = [
                {
                    'name': 'Беспроводные наушники SoundPro X3',
                    'slug': 'soundpro-x3',
                    'description': 'Премиальные беспроводные наушники с активным шумоподавлением. 40 часов работы, быстрая зарядка, глубокий бас.',
                    'price': 5990,
                    'old_price': 7990,
                    'specs': '{"Тип": "Полноразмерные", "Подключение": "Bluetooth 5.3", "Время работы": "40 часов", "Вес": "250 г"}',
                    'category_id': category.id,
                    'image_main': 'product1.jpg',
                    'is_featured': True
                },
                {
                    'name': 'TWS-наушники AirBeats Mini',
                    'slug': 'airbeats-mini',
                    'description': 'Компактные TWS-наушники с кейсом-повербанком. Идеальны для спорта.',
                    'price': 3490,
                    'specs': '{"Тип": "Внутриканальные", "Подключение": "Bluetooth 5.2", "Время работы": "6+24 часа", "Защита": "IPX4"}',
                    'category_id': category.id,
                    'image_main': 'product2.jpg',
                    'is_featured': True
                }
            ]
            
            for prod in products:
                product = Product(**prod)
                db.session.add(product)
            
            db.session.commit()
            print("✅ Тестовые товары созданы")