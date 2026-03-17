from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.utils import timezone

class Application(models.Model):
    # Статусы заявки
    STATUS_NEW = 'new'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_CHOICES = [
        (STATUS_NEW, 'Новая'),
        (STATUS_IN_PROGRESS, 'Идет обучение'),
        (STATUS_COMPLETED, 'Обучение завершено'),
    ]

    # Способы оплаты
    PAYMENT_CASH = 'cash'
    PAYMENT_TRANSFER = 'transfer'
    PAYMENT_CHOICES = [
        (PAYMENT_CASH, 'Наличными'),
        (PAYMENT_TRANSFER, 'Переводом по номеру телефона'),
    ]

    # Курсы (теперь пользователь вводит текстом)
    course = models.CharField(max_length=200, verbose_name='Название курса')
    
    # Поля заявки
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications', verbose_name='Пользователь')
    desired_start_date = models.DateField(verbose_name='Желаемая дата начала')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, verbose_name='Способ оплаты')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW, verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    # Поля для отзыва
    review_text = models.TextField(blank=True, null=True, verbose_name='Текст отзыва')
    review_rating = models.IntegerField(
        blank=True, null=True, 
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Оценка (1-5)'
    )
    review_created_at = models.DateTimeField(blank=True, null=True, verbose_name='Дата отзыва')

    def can_leave_review(self):
        """Можно ли оставить отзыв (только для завершенных курсов и если отзыва еще нет)"""
        return self.status == self.STATUS_COMPLETED and not self.review_text

    def clean(self):
        """Валидация даты - нельзя выбрать дату в прошлом"""
        from django.core.exceptions import ValidationError
        if self.desired_start_date and self.desired_start_date < timezone.now().date():
            raise ValidationError('Дата начала не может быть в прошлом')

    def __str__(self):
        return f"Заявка #{self.id} от {self.user.username}"

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']