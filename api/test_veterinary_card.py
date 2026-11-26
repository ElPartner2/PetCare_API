
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from rest_framework.test import APIClient

from .models import Pet


class VeterinaryCardTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(
            username='petowner',
            email='owner@example.com',
            password='TestPassword2026!',
            first_name='Sofia',
            last_name='Martinez',
            phone='6641234567'
        )

        self.pet = Pet.objects.create(
            owner=self.owner,
            name='Tica',
            species='dog',
            breed='Caramelo',
            birth_date=date(2022, 6, 19),
            sex='female'
        )

        self.owner_client = APIClient()
        self.owner_client.force_authenticate(user=self.owner)

        self.public_client = APIClient()

        response = self.owner_client.get(
            f'/api/pets/{self.pet.id}/carnet/'
        )

        self.token = response.data['token']
        self.url = f'/api/carnets/{self.token}/'

    def test_public_card_hides_contact(self):
        response = self.public_client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Tica')
        self.assertIsNone(response.data['owner_name'])
        self.assertIsNone(response.data['owner_phone'])
        self.assertNotIn('medical_records', response.data)
        self.assertNotIn('owner', response.data)

    def test_owner_can_authorize_contact(self):
        self.owner_client.patch(
            f'/api/pets/{self.pet.id}/carnet/',
            {'share_contact': True},
            format='json'
        )

        response = self.public_client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data['owner_name'],
            'Sofia Martinez'
        )
        self.assertEqual(
            response.data['owner_phone'],
            '6641234567'
        )

    def test_renewing_card_invalidates_old_qr(self):
        response = self.owner_client.post(
            f'/api/pets/{self.pet.id}/renovar-carnet/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(
            response.data['token'],
            self.token
        )

        old_response = self.public_client.get(self.url)

        self.assertEqual(old_response.status_code, 404)

        new_url = (
            f"/api/carnets/{response.data['token']}/"
        )

        new_response = self.public_client.get(new_url)

        self.assertEqual(new_response.status_code, 200)

    def test_other_user_cannot_manage_card(self):
        other_user = get_user_model().objects.create_user(
            username='otherowner',
            email='other@example.com',
            password='OtherPassword2026!',
            phone='6640000000'
        )

        other_client = APIClient()
        other_client.force_authenticate(user=other_user)

        response = other_client.patch(
            f'/api/pets/{self.pet.id}/carnet/',
            {'share_contact': True},
            format='json'
        )

        self.assertEqual(response.status_code, 404)
