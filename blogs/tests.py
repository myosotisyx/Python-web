from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import BlogPost


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.writer = User.objects.create_user('小树')
        cls.reader = User.objects.create_user('青石')
        cls.post = BlogPost.objects.create(title='山路', text='去看云。', author=cls.writer)
        cls.edit = reverse('blogs:edit_post', args=[cls.post.pk])
        cls.detail = reverse('blogs:post_detail', args=[cls.post.pk])
        cls.new = reverse('blogs:new_post')

    def test_public_list_is_chronological_and_detail_is_public(self):
        older = BlogPost.objects.create(title='老街', text='下雨了。', author=self.reader)
        BlogPost.objects.filter(pk=older.pk).update(date_added=self.post.date_added - timedelta(days=1))
        response = self.client.get('/')
        self.assertEqual(list(response.context['posts']), [older, self.post])
        self.assertContains(response, '老街')
        self.assertContains(response, '山路')
        self.assertNotContains(response, self.edit)
        self.assertContains(self.client.get(self.detail), '去看云。')
        self.assertEqual(list(self.client.get('/?order=newest').context['posts']), [self.post, older])

    def test_equal_timestamps_use_primary_key_for_stable_order(self):
        other = BlogPost.objects.create(title='归途', text='穿过山谷。', author=self.reader)
        BlogPost.objects.filter(pk=other.pk).update(date_added=self.post.date_added)
        self.assertEqual(list(self.client.get('/').context['posts']), [self.post, other])
        self.assertEqual(list(self.client.get('/?order=newest').context['posts']), [other, self.post])

    def test_public_list_loads_authors_in_one_query(self):
        for count in (2, 20, 100):
            with self.subTest(count=count):
                BlogPost.objects.bulk_create([
                    BlogPost(title=f'手记 {i}', text='晴。', author=self.reader)
                    for i in range(BlogPost.objects.count(), count)
                ])
                # 在计数区间内渲染完整首页，让模板实际读取每篇文章的作者。
                with self.assertNumQueries(1):
                    response = self.client.get('/')
                self.assertContains(response, '青石', count=count - 1)
                # 对照组仅移除作者联查，使用同一份数据和模板。
                with patch.object(BlogPost.objects, 'select_related', return_value=BlogPost.objects.all()):
                    with self.assertNumQueries(count + 1):
                        baseline = self.client.get('/')
                self.assertEqual(response.content, baseline.content)

    def test_anonymous_cannot_open_or_submit_forms(self):
        for url in (self.new, self.edit):
            for response in (self.client.get(url), self.client.post(url, {'title': '雨', 'text': '风'})):
                self.assertRedirects(response, reverse('accounts:login') + '?next=' + url)
        self.assertEqual(BlogPost.objects.count(), 1)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, '山路')

    def test_another_user_cannot_edit_even_by_direct_post(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.reader)
        page = client.get(self.detail)
        self.assertNotContains(page, self.edit)
        self.assertEqual(client.get(self.edit).status_code, 403)
        # 使用当前读者的有效令牌，确认拒绝请求的是作者检查。
        response = client.post(self.edit, {
            'title': '新标题', 'text': '新内容', 'author': self.reader.pk,
            'csrfmiddlewaretoken': client.cookies['csrftoken'].value,
        })
        self.assertContains(response, '只有文章作者可以修改内容', status_code=403)
        self.post.refresh_from_db()
        self.assertEqual((self.post.title, self.post.text, self.post.author), ('山路', '去看云。', self.writer))

    def test_owner_can_create_and_edit_with_csrf_but_cannot_reassign_author(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.writer)
        page = client.get(self.new)
        self.assertContains(page, 'csrfmiddlewaretoken')
        data = {'title': '春天', 'text': '玉兰开了。', 'author': self.reader.pk}
        self.assertEqual(client.post(self.new, data).status_code, 403)
        data['csrfmiddlewaretoken'] = client.cookies['csrftoken'].value
        response = client.post(self.new, data)
        post = BlogPost.objects.get(title='春天')
        self.assertEqual(post.author, self.writer)
        detail = reverse('blogs:post_detail', args=[post.pk])
        self.assertRedirects(response, detail)
        edit = reverse('blogs:edit_post', args=[post.pk])
        self.assertContains(client.get(detail), edit)
        self.assertContains(client.get(edit), '玉兰开了。')
        original_time = post.date_added
        response = client.post(edit, {**data, 'title': '春分', 'text': '风暖了。'})
        self.assertRedirects(response, detail)
        post.refresh_from_db()
        self.assertEqual((post.title, post.text, post.author), ('春分', '风暖了。', self.writer))
        self.assertEqual(post.date_added, original_time)

    def test_invalid_form_does_not_replace_content(self):
        self.client.force_login(self.writer)
        response = self.client.post(self.edit, {'title': '   ', 'text': '未保存'})
        self.assertIn('title', response.context['form'].errors)
        self.assertContains(response, '未保存')
        self.post.refresh_from_db()
        self.assertEqual(self.post.text, '去看云。')

    def test_admin_adds_own_posts_and_cannot_rewrite_another_authors_post(self):
        admin = get_user_model().objects.create_superuser(username='admin')
        self.client.force_login(admin)
        data = {'title': '湖边', 'text': '清晨', 'author': self.reader.pk, '_save': '保存'}
        response = self.client.post(reverse('admin:blogs_blogpost_add'), data)
        self.assertRedirects(response, reverse('admin:blogs_blogpost_changelist'))
        self.assertEqual(BlogPost.objects.get(title='湖边').author, admin)
        change = reverse('admin:blogs_blogpost_change', args=[self.post.pk])
        self.assertEqual(self.client.post(change, data).status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, '山路')
