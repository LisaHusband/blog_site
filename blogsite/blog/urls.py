from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # 博客首页
    path('post/<int:pk>/', views.post_detail, name='post_detail'),  # 文章详情页
     path('change_language/<str:lang_code>/', views.change_language, name='change_language'),  # 语言切换
]
