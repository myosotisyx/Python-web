from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        # 作者和发布时间由服务器决定。
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': '给文章起个标题', 'autofocus': True}),
            'text': forms.Textarea(attrs={'placeholder': '从这里开始写…', 'rows': 10}),
        }
