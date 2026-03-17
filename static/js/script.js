// static/js/script.js

// Плавное скрытие сообщений
document.addEventListener('DOMContentLoaded', function() {
    // Автоматическое скрытие алертов через 5 секунд
    setTimeout(function() {
        let alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(function() {
                if (alert.parentNode) {
                    alert.remove();
                }
            }, 500);
        });
    }, 5000);

    // Добавляем параллакс эффект для слайдера
    let slider = document.querySelector('.carousel');
    if (slider) {
        window.addEventListener('scroll', function() {
            let scrolled = window.pageYOffset;
            let rate = scrolled * 0.3;
            slider.style.transform = 'translate3d(0px, ' + rate + 'px, 0px)';
        });
    }

    // Анимация появления элементов при скролле
    let animateElements = document.querySelectorAll('.card, .feature-icon');
    
    function checkScroll() {
        animateElements.forEach(function(element) {
            let elementPosition = element.getBoundingClientRect().top;
            let screenPosition = window.innerHeight / 1.3;
            
            if (elementPosition < screenPosition) {
                element.style.opacity = '1';
                element.style.transform = 'translateY(0)';
            }
        });
    }
    
    // Устанавливаем начальные стили для анимации
    animateElements.forEach(function(element) {
        element.style.opacity = '0';
        element.style.transform = 'translateY(30px)';
        element.style.transition = 'all 0.6s ease';
    });
    
    window.addEventListener('scroll', checkScroll);
    checkScroll(); // Проверяем при загрузке

    // Добавляем эффект свечения для кнопок при наведении
    let buttons = document.querySelectorAll('.btn-primary, .btn-success, .btn-warning');
    buttons.forEach(function(button) {
        button.addEventListener('mouseenter', function() {
            this.style.boxShadow = '0 20px 30px rgba(67, 97, 238, 0.4)';
        });
        button.addEventListener('mouseleave', function() {
            this.style.boxShadow = '0 10px 20px rgba(67, 97, 238, 0.3)';
        });
    });

    // Форматирование телефона
    let phoneInput = document.querySelector('input[name="phone"]');
    if (phoneInput) {
        phoneInput.addEventListener('input', function(e) {
            let x = e.target.value.replace(/\D/g, '').match(/(\d{0,1})(\d{0,3})(\d{0,3})(\d{0,2})(\d{0,2})/);
            e.target.value = !x[2] ? x[1] : '8(' + x[2] + ')' + x[3] + (x[4] ? '-' + x[4] : '') + (x[5] ? '-' + x[5] : '');
        });
    }

    // Добавляем счетчик символов для отзыва
    let reviewText = document.getElementById('id_review_text');
    if (reviewText) {
        let counter = document.createElement('small');
        counter.className = 'text-muted float-end';
        reviewText.parentNode.appendChild(counter);
        
        reviewText.addEventListener('input', function() {
            let remaining = 500 - this.value.length;
            counter.textContent = remaining + ' символов осталось';
            if (remaining < 50) {
                counter.style.color = '#f94144';
            } else {
                counter.style.color = '#6c757d';
            }
        });
    }

    // Плавный скролл к якорям
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            let target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

// Эффект печатающей машинки для заголовка (опционально)
function typeWriter(element, text, speed = 100) {
    let i = 0;
    element.innerHTML = '';
    function type() {
        if (i < text.length) {
            element.innerHTML += text.charAt(i);
            i++;
            setTimeout(type, speed);
        }
    }
    type();
}

// Если хочешь использовать эффект печатающей машинки для главного заголовка
let mainTitle = document.querySelector('.display-4');
if (mainTitle && mainTitle.textContent === 'Корочки.есть') {
    // Раскомментируй если хочешь включить
    // typeWriter(mainTitle, 'Корочки.есть', 150);
}