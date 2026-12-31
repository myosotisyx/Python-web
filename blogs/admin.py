from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'date_added']
    fields = ['title', 'text']
    search_fields = ['title', 'text', 'author__username']

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        if obj is not None and obj.author_id != request.user.pk:
            return False
        return super().has_change_permission(request, obj)
