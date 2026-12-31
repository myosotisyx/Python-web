from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):
    def test_register_logout_login_and_return_to_writing(self):
        password = 'River-trail-42!'
        response = self.client.post(reverse('accounts:register'), {
            'username': '小树', 'password1': password, 'password2': password,
        }, follow=True)
        self.assertContains(response, '小树')
        self.assertTrue(response.wsgi_request.user.is_authenticated)

        self.assertRedirects(self.client.post(reverse('accounts:logout')), '/')
        editor = reverse('blogs:new_post')
        response = self.client.get(editor, follow=True)
        self.assertContains(response, '请先登录')
        response = self.client.post(reverse('accounts:login'), {
            'username': '小树', 'password': password, 'next': editor,
        })
        self.assertRedirects(response, editor)

    def test_mismatched_passwords_do_not_create_user(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': '小树', 'password1': 'River-trail-42!', 'password2': 'different',
        })
        self.assertIn('password2', response.context['form'].errors)
        self.assertFalse(get_user_model().objects.exists())
