from rest_framework import serializers
from .models import User, PerevalAdded, PerevalImage


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email', 'phone', 'fam', 'name', 'otc']
        read_only_fields = ['email', 'phone', 'fam', 'name', 'otc']  # Нельзя менять!

    def validate_phone(self, value):
        if not value.replace('+', '').isdigit():
            raise serializers.ValidationError("Номер телефона должен содержать только цифры")
        return value


class ImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerevalImage
        fields = ['id', 'title', 'img']
        read_only_fields = ['id']


class PerevalDetailSerializer(serializers.ModelSerializer):
    """Для детального просмотра перевала (GET /submitData/<id>/)"""
    user = UserSerializer(read_only=True)
    images = ImageSerializer(many=True, read_only=True)

    class Meta:
        model = PerevalAdded
        fields = [
            'id', 'beauty_title', 'title', 'other_titles', 'connect',
            'add_time', 'status', 'date_added', 'user', 'latitude',
            'longitude', 'height', 'winter', 'summer', 'autumn',
            'spring', 'images', 'raw_data'
        ]
        read_only_fields = ['id', 'date_added', 'status', 'user', 'raw_data']


class PerevalCreateSerializer(serializers.Serializer):
    """Для создания перевала (POST /submitData/)"""
    beauty_title = serializers.CharField(required=False, allow_blank=True)
    title = serializers.CharField(required=True)
    other_titles = serializers.CharField(required=False, allow_blank=True)
    connect = serializers.CharField(required=False, allow_blank=True)
    add_time = serializers.DateTimeField(required=True)

    user = UserSerializer(required=True)

    coords = serializers.DictField(required=True)
    level = serializers.DictField(required=True)

    images = ImageSerializer(many=True, required=False, default=list)

    def validate_coords(self, value):
        required_fields = ['latitude', 'longitude', 'height']
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"Отсутствует поле {field} в координатах")
        return value

    def validate_level(self, value):
        allowed_seasons = ['winter', 'summer', 'autumn', 'spring']
        for season in allowed_seasons:
            if season not in value:
                value[season] = ''
        return value

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        coords = validated_data.pop('coords')
        level = validated_data.pop('level')
        images_data = validated_data.pop('images')

        user, created = User.objects.get_or_create(
            email=user_data['email'],
            defaults=user_data
        )

        pereval = PerevalAdded.objects.create(
            user=user,
            latitude=coords['latitude'],
            longitude=coords['longitude'],
            height=coords['height'],
            winter=level.get('winter', ''),
            summer=level.get('summer', ''),
            autumn=level.get('autumn', ''),
            spring=level.get('spring', ''),
            raw_data={
                'beauty_title': validated_data.get('beauty_title', ''),
                'title': validated_data.get('title', ''),
                'other_titles': validated_data.get('other_titles', ''),
                'connect': validated_data.get('connect', ''),
                'add_time': validated_data.get('add_time').isoformat(),
                'user': user_data,
                'coords': coords,
                'level': level,
                'images': images_data
            },
            **validated_data
        )

        for img_data in images_data:
            PerevalImage.objects.create(
                pereval=pereval,
                img=img_data.get('img', ''),
                title=img_data.get('title', '')
            )

        return pereval


class PerevalUpdateSerializer(serializers.ModelSerializer):
    """Для обновления перевала (PATCH /submitData/<id>/)"""
    coords = serializers.DictField(required=False)
    level = serializers.DictField(required=False)
    images = ImageSerializer(many=True, required=False)

    class Meta:
        model = PerevalAdded
        fields = [
            'beauty_title', 'title', 'other_titles', 'connect',
            'add_time', 'coords', 'level', 'images'
        ]

    def validate(self, data):
        # Проверяем, что перевал в статусе "new"
        instance = self.instance
        if instance.status != 'new':
            raise serializers.ValidationError(
                f"Нельзя редактировать перевал со статусом '{instance.status}'. "
                f"Редактирование возможно только при статусе 'new'."
            )
        return data

    def update(self, instance, validated_data):
        # Обрабатываем координаты
        if 'coords' in validated_data:
            coords = validated_data.pop('coords')
            instance.latitude = coords.get('latitude', instance.latitude)
            instance.longitude = coords.get('longitude', instance.longitude)
            instance.height = coords.get('height', instance.height)

        # Обрабатываем уровни сложности
        if 'level' in validated_data:
            level = validated_data.pop('level')
            instance.winter = level.get('winter', instance.winter)
            instance.summer = level.get('summer', instance.summer)
            instance.autumn = level.get('autumn', instance.autumn)
            instance.spring = level.get('spring', instance.spring)

        # Обрабатываем изображения
        if 'images' in validated_data:
            images_data = validated_data.pop('images')
            # Удаляем старые изображения
            instance.images.all().delete()
            # Создаем новые
            for img_data in images_data:
                PerevalImage.objects.create(
                    pereval=instance,
                    img=img_data.get('img', ''),
                    title=img_data.get('title', '')
                )

        # Обновляем raw_data
        if instance.raw_data:
            raw_data = instance.raw_data.copy()
            for key in ['beauty_title', 'title', 'other_titles', 'connect', 'add_time']:
                if key in validated_data:
                    raw_data[key] = validated_data[key]
            if 'coords' in locals():
                raw_data['coords'] = coords
            if 'level' in locals():
                raw_data['level'] = level
            if 'images' in locals():
                raw_data['images'] = [
                    {'title': img.get('title', ''), 'img': img.get('img', '')}
                    for img in images_data
                ]
            instance.raw_data = raw_data

        # Обновляем остальные поля
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance


class PerevalListSerializer(serializers.ModelSerializer):
    """Для списка перевалов (GET /submitData/?user__email=<email>)"""
    user = UserSerializer(read_only=True)

    class Meta:
        model = PerevalAdded
        fields = ['id', 'title', 'beauty_title', 'status', 'date_added', 'user']