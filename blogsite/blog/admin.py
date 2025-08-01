from django.contrib import admin
from .models import Post

class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at', 'updated_at', 'is_visible')  # 显示是否可见字段
    list_filter = ('is_visible',)  # 提供可见性筛选
    search_fields = ('title', 'content')  # 提供搜索功能
    list_editable = ('is_visible',)  # 让管理员直接在列表页编辑是否可见

admin.site.register(Post, PostAdmin)
