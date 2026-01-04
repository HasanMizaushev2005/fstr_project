from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import PerevalAdded, User
from .serializers import (
    PerevalCreateSerializer,
    PerevalDetailSerializer,
    PerevalUpdateSerializer,
    PerevalListSerializer
)
import logging

logger = logging.getLogger(__name__)


class SubmitDataView(APIView):
    """
    API endpoint для отправки данных о перевале
    POST /api/v1/submitData/
    """
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            serializer = PerevalCreateSerializer(data=request.data)

            if serializer.is_valid():
                pereval = serializer.save()

                logger.info(f"Новый перевал: ID={pereval.id}, Статус={pereval.status}")

                return Response({
                    'status': status.HTTP_200_OK,
                    'message': 'Отправлено успешно',
                    'id': pereval.id
                }, status=status.HTTP_201_CREATED)

            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                'message': 'Неверный запрос',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Ошибка при создании перевала: {str(e)}")
            return Response({
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'message': 'Ошибка сервера',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PerevalDetailView(APIView):
    """
    API endpoint для работы с конкретным перевалом
    GET /api/v1/submitData/<id>/ - получить перевал по ID
    PATCH /api/v1/submitData/<id>/ - отредактировать перевал
    """
    permission_classes = [AllowAny]

    def get(self, request, pk):
        """
        Получить информацию о перевале по ID
        """
        try:
            pereval = get_object_or_404(PerevalAdded, pk=pk)
            serializer = PerevalDetailSerializer(pereval)

            logger.info(f"Получен перевал ID={pk}")

            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"Ошибка при получении перевала ID={pk}: {str(e)}")
            return Response({
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'message': 'Ошибка сервера'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def patch(self, request, pk):
        """
        Редактировать перевал (только если статус = 'new')
        """
        try:
            pereval = get_object_or_404(PerevalAdded, pk=pk)

            serializer = PerevalUpdateSerializer(
                pereval,
                data=request.data,
                partial=True  # Разрешаем частичное обновление
            )

            if serializer.is_valid():
                serializer.save()

                logger.info(f"Перевал ID={pk} успешно отредактирован")

                return Response({
                    'state': 1,
                    'message': 'Запись успешно отредактирована'
                }, status=status.HTTP_200_OK)

            # Если ошибки валидации
            error_message = ""
            if 'non_field_errors' in serializer.errors:
                error_message = serializer.errors['non_field_errors'][0]
            else:
                error_message = "Неверные данные для обновления"

            logger.warning(f"Ошибка редактирования перевала ID={pk}: {error_message}")

            return Response({
                'state': 0,
                'message': error_message
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Ошибка при редактировании перевала ID={pk}: {str(e)}")
            return Response({
                'state': 0,
                'message': f'Ошибка сервера: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PerevalListView(APIView):
    """
    API endpoint для получения списка перевалов
    GET /api/v1/submitData/?user__email=<email> - все перевалы пользователя
    GET /api/v1/submitData/?status=<status> - фильтрация по статусу
    """
    permission_classes = [AllowAny]

    def get(self, request):
        """
        Получить список перевалов с фильтрацией
        """
        try:
            queryset = PerevalAdded.objects.all()

            # Фильтрация по email пользователя
            user_email = request.query_params.get('user__email', None)
            if user_email:
                try:
                    user = User.objects.get(email=user_email)
                    queryset = queryset.filter(user=user)
                except User.DoesNotExist:
                    return Response({
                        'status': status.HTTP_404_NOT_FOUND,
                        'message': f'Пользователь с email {user_email} не найден'
                    }, status=status.HTTP_404_NOT_FOUND)

            # Фильтрация по статусу
            status_filter = request.query_params.get('status', None)
            if status_filter:
                if status_filter in ['new', 'pending', 'accepted', 'rejected']:
                    queryset = queryset.filter(status=status_filter)
                else:
                    return Response({
                        'status': status.HTTP_400_BAD_REQUEST,
                        'message': 'Неверный статус. Допустимые значения: new, pending, accepted, rejected'
                    }, status=status.HTTP_400_BAD_REQUEST)

            # Сортировка по дате добавления (новые сначала)
            queryset = queryset.order_by('-date_added')

            serializer = PerevalListSerializer(queryset, many=True)

            logger.info(f"Получен список перевалов. "
                        f"Фильтры: email={user_email}, status={status_filter}. "
                        f"Найдено: {queryset.count()} записей")

            return Response({
                'count': queryset.count(),
                'results': serializer.data
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"Ошибка при получении списка перевалов: {str(e)}")
            return Response({
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'message': 'Ошибка сервера'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)