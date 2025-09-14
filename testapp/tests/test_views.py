from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_data = {
            'num1': 2.5,
            'num2': 3.7,
            'operation': 'add'
        }

    def test_get_endpoint(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        calculation = Calculation.objects.first()
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.0)

        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_post_endpoint_successful_addition(self):
        url = reverse('calculation-list')
        response = self.client.post(url, self.calculation_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['num1'], 2.5)
        self.assertEqual(response.data['num2'], 3.7)
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(response.data['result'], 6.2)

    def test_post_endpoint_addition_with_zero_and_negative(self):
        url = reverse('calculation-list')
        data = {'num1': 0.0, 'num2': -5.1, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.1)

    def test_post_endpoint_rejection_of_invalid_input_type(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 4.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_post_endpoint_rejection_due_to_exceeding_maximum_allowed_value(self):
        url = reverse('calculation-list')
        data = {'num1': 500.5, 'num2': 500.6, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_endpoint_successful_subtraction(self):
        url = reverse('calculation-list')
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.3)

    def test_post_endpoint_subtraction_with_negative(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': -5.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15.0)

    def test_post_endpoint_rejection_of_invalid_input_type_subtraction(self):
        url = reverse('calculation-list')
        data = {'num1': 10.5, 'num2': 'abc', 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_endpoint_successful_multiplication(self):
        url = reverse('calculation-list')
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_endpoint_multiplication_with_negative(self):
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'num2': -2.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -10.0)

    def test_post_endpoint_rejection_of_invalid_input_type_multiplication(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_post_endpoint_successful_division(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_division_with_negative(self):
        url = reverse('calculation-list')
        data = {'num1': -10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.0)

    def test_post_endpoint_rejection_of_division_by_zero(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertIn('Cannot divide by zero.', response.data['non_field_errors'])

    def test_post_endpoint_rejection_of_invalid_input_type_division(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_put_endpoint(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        data = {'num1': 20.0, 'num2': 10.0, 'operation': 'subtract'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 20.0)
        self.assertEqual(response.data['num2'], 10.0)
        self.assertEqual(response.data['operation'], 'subtract')
        self.assertEqual(response.data['result'], 10.0)

        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_endpoint(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)