from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .serializers import PerevalCreateSerializer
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
            logger.error(f"Ошибка: {str(e)}")
            return Response({
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'message': 'Ошибка сервера',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)