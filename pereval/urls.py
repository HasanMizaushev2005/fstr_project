from django.urls import path
from .views import SubmitDataView, PerevalDetailView, PerevalListView

urlpatterns = [
    # POST /submitData/ - создать новый перевал (Спринт 1)
    path('submitData/', SubmitDataView.as_view(), name='submit-data'),

    # GET /submitData/<id>/ - получить перевал по ID (Спринт 2)
    # PATCH /submitData/<id>/ - редактировать перевал (Спринт 2)
    path('submitData/<int:pk>/', PerevalDetailView.as_view(), name='pereval-detail'),

    # GET /submitData/?user__email=<email> - перевалы пользователя (Спринт 2)
    # GET /submitData/?status=<status> - фильтрация по статусу (Спринт 2)
    path('submitData/list/', PerevalListView.as_view(), name='pereval-list'),
]