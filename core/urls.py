from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, RecordViewSet, DashboardView

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'records', RecordViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/', DashboardView.as_view()),
]