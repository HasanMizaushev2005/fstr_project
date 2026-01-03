from rest_framework import serializers
from .models import User, PerevalAdded, PerevalImage
from datetime import datetime


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email', 'phone', 'fam', 'name', 'otc']

    def validate_phone(self, value):
        if not value.replace('+', '').isdigit():
            raise serializers.ValidationError("Номер телефона должен содержать только цифры")
        return value


class ImageSerializer(serializers.Serializer):
    data = serializers.CharField(required=False, allow_blank=True)
    title = serializers.CharField(required=False, allow_blank=True)


class PerevalCreateSerializer(serializers.Serializer):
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
                img=img_data.get('data', ''),
                title=img_data.get('title', '')
            )

        return pereval