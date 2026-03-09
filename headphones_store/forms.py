from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, IntegerField, BooleanField, SelectField, PasswordField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, Email

class ProductForm(FlaskForm):
    """Форма для добавления товара"""
    name = StringField('Название товара', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Описание', validators=[DataRequired()])
    price = IntegerField('Цена (₽)', validators=[DataRequired(), NumberRange(min=1)])
    old_price = IntegerField('Старая цена (₽)', validators=[Optional()])
    specs = TextAreaField('Характеристики (JSON)', validators=[Optional()])
    category_id = SelectField('Категория', coerce=int, validators=[DataRequired()])
    in_stock = BooleanField('В наличии', default=True)
    is_featured = BooleanField('Рекомендуемый', default=False)
    
    image_main = FileField('Главное фото', validators=[
        DataRequired(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])
    image_1 = FileField('Дополнительное фото 1', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])
    image_2 = FileField('Дополнительное фото 2', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])
    image_3 = FileField('Дополнительное фото 3', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])

class ProductEditForm(FlaskForm):
    """Форма для редактирования"""
    name = StringField('Название товара', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Описание', validators=[DataRequired()])
    price = IntegerField('Цена (₽)', validators=[DataRequired(), NumberRange(min=1)])
    old_price = IntegerField('Старая цена (₽)', validators=[Optional()])
    specs = TextAreaField('Характеристики (JSON)', validators=[Optional()])
    category_id = SelectField('Категория', coerce=int, validators=[DataRequired()])
    in_stock = BooleanField('В наличии', default=True)
    is_featured = BooleanField('Рекомендуемый', default=False)
    
    image_main = FileField('Главное фото', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])
    image_1 = FileField('Дополнительное фото 1', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])
    image_2 = FileField('Дополнительное фото 2', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])
    image_3 = FileField('Дополнительное фото 3', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения!')
    ])

class OrderForm(FlaskForm):
    """Форма оформления заказа"""
    name = StringField('Ваше имя', validators=[DataRequired(), Length(max=100)])
    phone = StringField('Телефон', validators=[DataRequired(), Length(max=20)])
    email = StringField('Email', validators=[Optional(), Email()])
    address = TextAreaField('Адрес доставки', validators=[DataRequired()])

class LoginForm(FlaskForm):
    """Форма входа в админку"""
    username = StringField('Логин', validators=[DataRequired(), Length(max=50)])
    password = PasswordField('Пароль', validators=[DataRequired()])