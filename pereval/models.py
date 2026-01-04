from django.db import models


class User(models.Model):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    fam = models.CharField(max_length=100)
    name = models.CharField(max_length=100)
    otc = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.fam} {self.name} ({self.email})"

    def get_perevals(self):
        """Все перевалы пользователя"""
        return self.perevals.all()


class PerevalAdded(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('pending', 'В работе'),
        ('accepted', 'Принят'),
        ('rejected', 'Отклонен'),
    ]

    date_added = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='perevals')
    beauty_title = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255)
    other_titles = models.CharField(max_length=255, blank=True, null=True)
    connect = models.TextField(blank=True, null=True)
    add_time = models.DateTimeField()

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='new')

    latitude = models.FloatField()
    longitude = models.FloatField()
    height = models.IntegerField()

    winter = models.CharField(max_length=10, blank=True, null=True)
    summer = models.CharField(max_length=10, blank=True, null=True)
    autumn = models.CharField(max_length=10, blank=True, null=True)
    spring = models.CharField(max_length=10, blank=True, null=True)

    raw_data = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    def can_be_edited(self):
        """Можно ли редактировать перевал?"""
        return self.status == 'new'

    def get_coords_dict(self):
        """Координаты в виде словаря"""
        return {
            'latitude': self.latitude,
            'longitude': self.longitude,
            'height': self.height
        }

    def get_level_dict(self):
        """Уровни сложности в виде словаря"""
        return {
            'winter': self.winter or '',
            'summer': self.summer or '',
            'autumn': self.autumn or '',
            'spring': self.spring or ''
        }


class PerevalImage(models.Model):
    pereval = models.ForeignKey(PerevalAdded, on_delete=models.CASCADE, related_name='images')
    date_added = models.DateTimeField(auto_now_add=True)
    img = models.TextField(blank=True, null=True)  # Base64 encoded image
    title = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Изображение {self.title or 'без названия'} для {self.pereval.title}"