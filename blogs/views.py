from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    posts = BlogPost.objects.select_related('author')
    newest_first = request.GET.get('order') == 'newest'
    if newest_first:
        posts = posts.reverse()
    return render(request, 'blogs/index.html', {'posts': posts, 'newest_first': newest_first})


def post_detail(request, pk):
    post = get_object_or_404(BlogPost.objects.select_related('author'), pk=pk)
    return render(request, 'blogs/post_detail.html', {'post': post})


@login_required
def new_post(request):
    form = BlogPostForm(request.POST if request.method == 'POST' else None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blogs:post_detail', pk=post.pk)
    return render(request, 'blogs/post_form.html', {'form': form})


@login_required
def edit_post(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    # 先校验作者，再处理表单。直接访问网址和提交数据都必须通过检查。
    if post.author_id != request.user.pk:
        raise PermissionDenied

    form = BlogPostForm(request.POST if request.method == 'POST' else None, instance=post)
    if form.is_valid():
        form.save()
        return redirect('blogs:post_detail', pk=post.pk)
    return render(request, 'blogs/post_form.html', {'form': form, 'post': post})
