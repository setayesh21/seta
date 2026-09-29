from django.test import TestCase
from django.urls import reverse

from .models import SiteCustomization, User


class CustomizerSettingsTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username='customizer-admin',
            password='test-pass',
            role='athlete',
            is_staff=True,
        )
        self.regular = User.objects.create_user(
            username='regular-user',
            password='test-pass',
            role='athlete',
        )
        self.url = reverse('first:customizer_settings')

    def test_settings_get_is_public_and_returns_defaults(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['enabled'])
        self.assertEqual(response.json()['elements'], [])

    def test_only_staff_can_save_settings(self):
        self.client.force_login(self.regular)

        response = self.client.post(
            self.url,
            data='{"primaryColor":"#112233"}',
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(SiteCustomization.objects.exists())

    def test_staff_settings_are_persisted_and_sanitized(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            self.url,
            data=(
                '{"preset":"emerald","primaryColor":"#10b981",'
                '"headerBg":"#0f172a","themeMode":"dark",'
                '"borderRadius":"8px","pagePath":"/",'
                '"elements":[{"selector":"#hero","x":42,"y":-15}]}'
            ),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        saved = SiteCustomization.objects.get(pk='global').data
        self.assertTrue(saved['enabled'])
        self.assertEqual(saved['primaryColor'], '#10b981')
        self.assertEqual(saved['elements'][0]['x'], 42)
        self.assertEqual(saved['elements'][0]['y'], -15)
