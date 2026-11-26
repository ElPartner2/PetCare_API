
import uuid

from django.shortcuts import get_object_or_404
from django.core.exceptions import (
    ValidationError as DjangoValidationError
)
from django.db.models.deletion import ProtectedError

from rest_framework import (
    serializers,
    viewsets,
    status,
)
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.generics import CreateAPIView
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied
from rest_framework.throttling import AnonRateThrottle

from .models import Pet, MedicalRecord, PetCardAccess
from .serializers import (
    MedicalRecordSerializer,
    PetSerializer,
    UserRegistrationSerializer,
    VeterinaryPetSerializer,
)


class UserRegistrationView(CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


class PetViewSet(viewsets.ModelViewSet):
    serializer_class = PetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Pet.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    # Consultar o configurar el carnet del propietario
    @action(
        detail=True,
        methods=['get', 'patch'],
        url_path='carnet'
    )
    def carnet(self, request, pk=None):
        pet = self.get_object()

        card, _ = PetCardAccess.objects.get_or_create(
            pet=pet
        )

        if request.method == 'PATCH':
            share_contact = request.data.get('share_contact')

            if not isinstance(share_contact, bool):
                return Response(
                    {
                        'share_contact':
                            'Debe ser verdadero o falso.'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            card.share_contact = share_contact
            card.save(update_fields=['share_contact'])

        return Response({
            'token': str(card.token),
            'share_contact': card.share_contact,
        })

    # Invalidar el QR anterior y generar uno nuevo
    @action(
        detail=True,
        methods=['post'],
        url_path='renovar-carnet'
    )
    def renovar_carnet(self, request, pk=None):
        pet = self.get_object()

        card, _ = PetCardAccess.objects.get_or_create(
            pet=pet
        )

        card.token = uuid.uuid4()
        card.save(update_fields=['token'])

        return Response({
            'token': str(card.token),
            'share_contact': card.share_contact,
        })

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        try:
            instance.delete()
            return Response(
                status=status.HTTP_204_NO_CONTENT
            )
        except DjangoValidationError as error:
            return Response(
                {'detail': error.messages},
                status=status.HTTP_409_CONFLICT
            )
        except ProtectedError:
            return Response(
                {
                    'detail':
                        'Cannot delete a pet with associated medical records.'
                },
                status=status.HTTP_409_CONFLICT
            )


class VeterinaryCardThrottle(AnonRateThrottle):
    rate = '30/min'


class VeterinaryCardView(APIView):
    # Se autoriza mediante el identificador del QR
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [VeterinaryCardThrottle]

    def get(self, request, token):
        card = get_object_or_404(
            PetCardAccess.objects.select_related(
                'pet',
                'pet__owner'
            ),
            token=token,
            pet__status='active'
        )

        serializer = VeterinaryPetSerializer(
            card.pet,
            context={
                'request': request,
                'share_contact': card.share_contact,
            }
        )

        response = Response(serializer.data)
        response['Cache-Control'] = 'no-store'

        return response


class MedicalRecordViewSet(viewsets.ModelViewSet):
    serializer_class = MedicalRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = MedicalRecord.objects.filter(
            pet__owner=self.request.user,
            is_deleted=False,
        )

        pet_id = self.request.query_params.get('pet')

        if pet_id:
            try:
                pet_id = serializers.UUIDField().run_validation(
                    pet_id
                )
            except serializers.ValidationError:
                raise serializers.ValidationError({
                    'pet': 'Must be a valid UUID.'
                })

            queryset = queryset.filter(pet_id=pet_id)

        return queryset

    def perform_create(self, serializer):
        pet = serializer.validated_data['pet']

        if pet.owner_id != self.request.user.id:
            raise PermissionDenied(
                'You cannot add a medical record to another user’s pet.'
            )

        serializer.save()

    def perform_update(self, serializer):
        pet = serializer.validated_data.get('pet')

        if pet and pet.owner_id != self.request.user.id:
            raise PermissionDenied(
                'You cannot reassign a medical record to another user’s pet.'
            )

        serializer.save()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.soft_delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
