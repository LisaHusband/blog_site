from django.shortcuts import redirect, render, get_object_or_404
from .models import Post, Reaction, Comment
from django.core.paginator import Paginator
from django.utils import translation
import urllib.parse
import json
from django.http import JsonResponse

# 博客首页，展示所有博客文章
def home(request):
    # 获取当前语言
    language = translation.get_language()

    post_list = Post.objects.filter(is_visible=True).order_by('-created_at')
    paginator = Paginator(post_list, 6)  # 每页显示 6 篇文章
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'home.html', {'page_obj': page_obj})
# 文章详情页
# def post_detail(request, pk):
#     post = Post.objects.get(pk=pk)
#     return render(request, 'post_detail.html', {'post': post})

def change_language(request, lang_code):
    lang_code = urllib.parse.quote(lang_code)
    # 切换语言并返回首页
    translation.activate(lang_code)
    request.session['django_language'] = lang_code
    return redirect('home')

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    
    # Handle Like or Dislike
    if request.method == "POST" and 'comment' not in request.POST:
        reaction_type = request.POST.get('reaction_type')
        ip_address = request.META.get('REMOTE_ADDR')  # Get the user's IP address
        
        if reaction_type not in ['like', 'dislike']:
            return JsonResponse({'error': 'Invalid reaction type'}, status=400)

        # Check if this user/IP has already reacted
        # if Reaction.objects.filter(post=post, ip_address=ip_address, reaction_type=reaction_type).exists():
        #     return JsonResponse({'error': f'You have already {reaction_type}d this post.'}, status=400)

        # Save reaction
        Reaction.objects.create(post=post, ip_address=ip_address, reaction_type=reaction_type)

        # Update the like/dislike counts
        Reaction.update_reaction_counts(post)

        return redirect('post_detail', pk=post.pk)

    # Handle Comment
    if request.method == "POST" and 'comment' in request.POST:
        ip_address = request.META.get('REMOTE_ADDR')
        comment_content = request.POST.get('comment')
        
        if len(comment_content) > 10:
            return JsonResponse({'error': 'Comment is too long. Limit to 10 characters.'}, status=400)

        # Check IP address limit
        if not Comment.validate_ip(ip_address):
            return JsonResponse({'error': 'You have exceeded the comment limit. You can comment up to 3 times every 10 minutes.'}, status=400)

        # Save comment
        comment = Comment(post=post, content=comment_content, ip_address=ip_address)
        comment.save()

        return redirect('post_detail', pk=post.pk)
    
    # Get all comments for the post
    comments = Comment.objects.filter(post=post).order_by('-created_at')
    
    return render(request, 'post_detail.html', {'post': post, 'comments': comments})