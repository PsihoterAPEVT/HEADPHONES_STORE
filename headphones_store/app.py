import os
import json

import uuid
import random
import string
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash

from config import Config
from models import db, Admin, Category, Product, Order
from forms import ProductForm, ProductEditForm, OrderForm, LoginForm

# Создание приложения
app = Flask(__name__)
app.config.from_object(Config)
@app.template_filter('from_json')
def from_json_filter(value):
    """Преобразует JSON строку в словарь для шаблонов"""
    try:
        return json.loads(value) if value else {}
    except:
        return {}

# Инициализация
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Пожалуйста, войдите для доступа'

# Создание папки для загрузок
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ============= ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =============

def allowed_file(filename):
    """Проверка расширения файла"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def save_file(file, prefix='product'):
    """Сохранение файла и возврат имени"""
    if file and file.filename:
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{prefix}_{uuid.uuid4().hex[:8]}.{ext}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        return filename
    return None

def generate_order_number():
    """Генерация уникального номера заказа"""
    return 'ORD-' + ''.join(random.choices(string.digits, k=8))

def get_cart():
    """Получение корзины из сессии"""
    return session.get('cart', [])

def update_cart(cart):
    """Обновление корзины в сессии"""
    session['cart'] = cart
    session.modified = True

def calculate_cart_total(cart):
    """Подсчет суммы корзины"""
    total = 0
    for item in cart:
        product = Product.query.get(item['product_id'])
        if product:
            total += product.price * item['quantity']
    return total

def get_cart_items():
    """Получение деталей корзины для отображения"""
    cart = get_cart()
    items = []
    total = 0
    
    for item in cart:
        product = Product.query.get(item['product_id'])
        if product:
            items.append({
                'product': product,
                'quantity': item['quantity']
            })
            total += product.price * item['quantity']
    
    return items, total

# ============= ЗАГРУЗЧИК ПОЛЬЗОВАТЕЛЯ =============

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

# ============= ИНИЦИАЛИЗАЦИЯ БАЗЫ =============

with app.app_context():
    db.create_all()
    
    # Создание админа по умолчанию
    if not Admin.query.first():
        admin = Admin(username=Config.ADMIN_USERNAME)
        admin.set_password(Config.ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.commit()
        print(f"✅ Админ создан: {Config.ADMIN_USERNAME} / {Config.ADMIN_PASSWORD}")
    
    # Создание базовых категорий
    if not Category.query.first():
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

# ============= ПУБЛИЧНЫЕ МАРШРУТЫ =============

@app.route('/')
def index():
    """Главная страница с каталогом"""
    products = Product.query.filter_by(in_stock=True).order_by(Product.created_at.desc()).limit(12).all()
    featured = Product.query.filter_by(is_featured=True, in_stock=True).limit(4).all()
    categories = Category.query.all()
    
    return render_template('index.html', 
                          products=products, 
                          featured=featured,
                          categories=categories)

@app.route('/category/<slug>')
def category(slug):
    """Страница категории"""
    category = Category.query.filter_by(slug=slug).first_or_404()
    products = Product.query.filter_by(category_id=category.id, in_stock=True).all()
    
    return render_template('category.html', category=category, products=products)

@app.route('/product/<slug>')
def product_detail(slug):
    """Страница товара"""
    product = Product.query.filter_by(slug=slug).first_or_404()
    product.views += 1
    db.session.commit()
    
    # Похожие товары
    similar = Product.query.filter_by(category_id=product.category_id, in_stock=True).filter(Product.id != product.id).limit(4).all()
    
    return render_template('product.html', product=product, similar=similar)

@app.route('/cart')
def cart():
    """Страница корзины"""
    items, total = get_cart_items()
    return render_template('cart.html', cart_items=items, total=total)

@app.route('/cart/add/<int:product_id>')
def add_to_cart(product_id):
    """Добавление в корзину"""
    product = Product.query.get_or_404(product_id)
    
    if not product.in_stock:
        flash('Товара нет в наличии', 'error')
        return redirect(request.referrer or url_for('product_detail', slug=product.slug))
    
    cart = get_cart()
    
    # Проверяем, есть ли уже товар в корзине
    found = False
    for item in cart:
        if item['product_id'] == product_id:
            item['quantity'] += 1
            found = True
            break
    
    if not found:
        cart.append({'product_id': product_id, 'quantity': 1})
    
    update_cart(cart)
    flash('Товар добавлен в корзину', 'success')
    
    return redirect(request.referrer or url_for('cart'))

@app.route('/cart/update/<int:product_id>/<int:quantity>')
def update_cart_quantity(product_id, quantity):
    """Обновление количества товара"""
    if quantity < 1:
        return redirect(url_for('cart'))
    
    product = Product.query.get_or_404(product_id)
    cart = get_cart()
    
    for item in cart:
        if item['product_id'] == product_id:
            item['quantity'] = min(quantity, 10)  # Максимум 10 шт
            break
    
    update_cart(cart)
    return redirect(url_for('cart'))

@app.route('/cart/remove/<int:product_id>')
def remove_from_cart(product_id):
    """Удаление из корзины"""
    cart = get_cart()
    cart = [item for item in cart if item['product_id'] != product_id]
    update_cart(cart)
    flash('Товар удален из корзины', 'success')
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Оформление заказа"""
    form = OrderForm()
    
    # Проверяем, есть ли товары в корзине
    items, total = get_cart_items()
    if not items:
        flash('Корзина пуста', 'error')
        return redirect(url_for('index'))
    
    if form.validate_on_submit():
        # Создание заказа
        order = Order(
            order_number=generate_order_number(),
            customer_name=form.name.data,
            customer_phone=form.phone.data,
            customer_email=form.email.data,
            delivery_address=form.address.data,
            items=json.dumps(get_cart(), ensure_ascii=False),
            total_amount=total
        )
        db.session.add(order)
        db.session.commit()
        
        # Очистка корзины
        session.pop('cart', None)
        
        return redirect(url_for('order_success', order_id=order.order_number))
    
    return render_template('checkout.html', form=form, total=total, cart_items=items)

@app.route('/order/success/<order_id>')
def order_success(order_id):
    """Страница успешного заказа"""
    order = Order.query.filter_by(order_number=order_id).first_or_404()
    return render_template('order_success.html', order=order)

@app.route('/search')
def search():
    """Поиск товаров"""
    query = request.args.get('q', '').strip()
    products = []
    
    if query:
        products = Product.query.filter(
            Product.name.ilike(f'%{query}%') | 
            Product.description.ilike(f'%{query}%')
        ).filter_by(in_stock=True).all()
    
    return render_template('search.html', products=products, query=query)

# ============= АДМИН-ПАНЕЛЬ =============

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Вход в админку"""
    form = LoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(username=form.username.data).first()
        if admin and admin.check_password(form.password.data):
            login_user(admin)
            flash('Вы успешно вошли', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Неверный логин или пароль', 'error')
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    """Выход из админки"""
    logout_user()
    flash('Вы вышли из системы', 'success')
    return redirect(url_for('index'))

@app.route('/admin')
@login_required
def admin_dashboard():
    """Главная админ-панели"""
    products = Product.query.order_by(Product.created_at.desc()).limit(10).all()
    orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    
    stats = {
        'total_products': Product.query.count(),
        'total_orders': Order.query.count(),
        'total_revenue': db.session.query(db.func.sum(Order.total_amount)).scalar() or 0,
        'out_of_stock': Product.query.filter_by(in_stock=False).count()
    }
    
    return render_template('admin/dashboard.html', 
                          products=products, 
                          orders=orders, 
                          stats=stats)

@app.route('/admin/products')
@login_required
def admin_products():
    """Управление товарами"""
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/products.html', products=products)

@app.route('/admin/products/add', methods=['GET', 'POST'])
@login_required
def admin_add_product():
    """Добавление товара"""
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    
    if form.validate_on_submit():
        # Сохраняем изображения
        image_main = save_file(form.image_main.data, 'main')
        image_1 = save_file(form.image_1.data, 'img1')
        image_2 = save_file(form.image_2.data, 'img2')
        image_3 = save_file(form.image_3.data, 'img3')
        
        # Создаем slug из названия
        slug = form.name.data.lower().replace(' ', '-').replace('"', '').replace("'", '')
        slug = ''.join(c for c in slug if c.isalnum() or c == '-')
        
        # Проверка уникальности slug
        base_slug = slug
        counter = 1
        while Product.query.filter_by(slug=slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        # Создание товара
        product = Product(
            name=form.name.data,
            slug=slug,
            description=form.description.data,
            price=form.price.data,
            old_price=form.old_price.data,
            specs=form.specs.data,
            category_id=form.category_id.data,
            in_stock=form.in_stock.data,
            is_featured=form.is_featured.data,
            image_main=image_main,
            image_1=image_1,
            image_2=image_2,
            image_3=image_3
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash(f'Товар "{product.name}" успешно добавлен!', 'success')
        return redirect(url_for('admin_products'))
    
    return render_template('admin/edit_product.html', form=form, title='Добавление товара', product=None)

@app.route('/admin/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_product(product_id):
    """Редактирование товара"""
    product = Product.query.get_or_404(product_id)
    form = ProductEditForm(obj=product)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.old_price = form.old_price.data
        product.specs = form.specs.data
        product.category_id = form.category_id.data
        product.in_stock = form.in_stock.data
        product.is_featured = form.is_featured.data
        
        # Обновление изображений
        if form.image_main.data:
            product.image_main = save_file(form.image_main.data, 'main')
        if form.image_1.data:
            product.image_1 = save_file(form.image_1.data, 'img1')
        if form.image_2.data:
            product.image_2 = save_file(form.image_2.data, 'img2')
        if form.image_3.data:
            product.image_3 = save_file(form.image_3.data, 'img3')
        
        db.session.commit()
        flash('Товар обновлен', 'success')
        return redirect(url_for('admin_products'))
    
    return render_template('admin/edit_product.html', form=form, product=product, title='Редактирование товара')

@app.route('/admin/products/delete/<int:product_id>')
@login_required
def admin_delete_product(product_id):
    """Удаление товара"""
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Товар удален', 'success')
    return redirect(url_for('admin_products'))

@app.route('/admin/orders')
@login_required
def admin_orders():
    """Управление заказами"""
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@app.route('/admin/orders/<int:order_id>')
@login_required
def admin_order_detail(order_id):
    """Детали заказа"""
    order = Order.query.get_or_404(order_id)
    items_data = json.loads(order.items)
    
    # Получаем полные данные о товарах
    cart_items = []
    for item in items_data:
        product = Product.query.get(item['product_id'])
        if product:
            cart_items.append({
                'product': product,
                'quantity': item['quantity']
            })
    
    return render_template('admin/order_detail.html', order=order, cart_items=cart_items)

@app.route('/admin/orders/update/<int:order_id>/<status>')
@login_required
def admin_update_order_status(order_id, status):
    """Обновление статуса заказа"""
    order = Order.query.get_or_404(order_id)
    order.status = status
    db.session.commit()
    flash(f'Статус заказа обновлен на "{status}"', 'success')
    return redirect(url_for('admin_orders'))

# ============= СТАТИЧЕСКИЕ ФАЙЛЫ =============

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    """Доступ к загруженным изображениям"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ============= API =============

@app.route('/api/stats')
def api_stats():
    """API для статистики"""
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    
    return jsonify({
        'products': total_products,
        'orders': total_orders,
        'revenue': float(total_revenue)
    })

# ============= ОБРАБОТЧИКИ ОШИБОК =============

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

# ============= ЗАПУСК =============

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)