
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    MedicalRecordViewSet,
    PetViewSet,
    UserRegistrationView,
    VeterinaryCardView,
)

router = DefaultRouter()

router.register(
    r'pets',
    PetViewSet,
    basename='pet'
)

router.register(
    r'medical-records',
    MedicalRecordViewSet,
    basename='medicalrecord'
)

urlpatterns = [
    path(
        'users/register/',
        UserRegistrationView.as_view(),
        name='user-register'
    ),
    path(
        'carnets/<uuid:token>/',
        VeterinaryCardView.as_view(),
        name='veterinary-card'
    ),
    path('', include(router.urls)),
]
