document.addEventListener('DOMContentLoaded', function() {
    'use strict';
    
    console.log('🎧 Headphones Store — стильный магазин техники');
    
    // ============= ПЛАВНАЯ ЗАГРУЗКА =============
    document.body.style.opacity = '0';
    document.body.style.transition = 'opacity 0.5s ease';
    setTimeout(() => {
        document.body.style.opacity = '1';
    }, 100);
    
    // ============= ГАЛЕРЕЯ ТОВАРА =============
    const mainImage = document.querySelector('.main-image');
    const thumbnails = document.querySelectorAll('.thumbnail');
    
    if (thumbnails.length && mainImage) {
        thumbnails.forEach(thumb => {
            thumb.addEventListener('click', function() {
                thumbnails.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
                mainImage.src = this.src.replace('thumb', 'main');
            });
        });
    }
    
    // ============= УВЕДОМЛЕНИЯ (АВТО-ЗАКРЫТИЕ) =============
    const flashMessages = document.querySelectorAll('.flash-message');
    
    flashMessages.forEach(message => {
        setTimeout(() => {
            message.style.opacity = '0';
            setTimeout(() => {
                if (message.parentNode) {
                    message.parentNode.removeChild(message);
                }
            }, 300);
        }, 5000);
    });
    
    // ============= КНОПКА "НАВЕРХ" =============
    const backToTop = document.createElement('button');
    backToTop.innerHTML = '↑';
    backToTop.className = 'back-to-top';
    backToTop.style.cssText = `
        position: fixed;
        bottom: 30px;
        right: 30px;
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: linear-gradient(145deg, #6b21a8, #9333ea);
        color: white;
        border: none;
        cursor: pointer;
        font-size: 24px;
        display: none;
        align-items: center;
        justify-content: center;
        z-index: 99;
        transition: all 0.3s ease;
        box-shadow: 0 0 20px rgba(107,33,168,0.5);
    `;
    
    document.body.appendChild(backToTop);
    
    window.addEventListener('scroll', function() {
        if (window.scrollY > 300) {
            backToTop.style.display = 'flex';
        } else {
            backToTop.style.display = 'none';
        }
    });
    
    backToTop.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
    
    // ============= КОРЗИНА: ОБНОВЛЕНИЕ КОЛИЧЕСТВА =============
    const quantityInputs = document.querySelectorAll('.cart-quantity-input');
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            const productId = this.dataset.productId;
            const quantity = this.value;
            if (quantity > 0) {
                window.location.href = `/cart/update/${productId}/${quantity}`;
            }
        });
    });
    
    // ============= ПОДТВЕРЖДЕНИЕ УДАЛЕНИЯ =============
    const deleteButtons = document.querySelectorAll('.delete-confirm');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('Вы уверены, что хотите удалить?')) {
                e.preventDefault();
            }
        });
    });
    
    // ============= ПАРАЛЛАКС ЭФФЕКТ =============
    const heroImage = document.querySelector('.hero-image');
    if (heroImage) {
        window.addEventListener('scroll', function() {
            const scroll = window.scrollY;
            if (scroll < 600) {
                heroImage.style.transform = `translateY(${scroll * 0.1}px)`;
            }
        });
    }
    
    console.log('✅ Все скрипты загружены');
});