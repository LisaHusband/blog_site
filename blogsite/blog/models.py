from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_visible = models.BooleanField(default=True)
    likes_count = models.IntegerField(default=0)  # Add likes count
    dislikes_count = models.IntegerField(default=0)  # Add dislikes count

    def __str__(self):
        return self.title

class Reaction(models.Model):
    LIKE = 'like'
    DISLIKE = 'dislike'
    REACTION_CHOICES = [
        (LIKE, 'Like'),
        (DISLIKE, 'Dislike')
    ]

    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)
    ip_address = models.GenericIPAddressField()
    reaction_type = models.CharField(max_length=7, choices=REACTION_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.reaction_type} on {self.post.title} by {self.user}' if self.user else f'{self.reaction_type} on {self.post.title} from {self.ip_address}'
    
    @staticmethod
    def update_reaction_counts(post):
        """ Update likes and dislikes count for a given post. """
        post.likes_count = Reaction.objects.filter(post=post, reaction_type=Reaction.LIKE).count()
        post.dislikes_count = Reaction.objects.filter(post=post, reaction_type=Reaction.DISLIKE).count()
        post.save()

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    content = models.CharField(max_length=10)  # Limit to 10 characters
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)  # Optional: User who commented
    ip_address = models.GenericIPAddressField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Comment on {self.post.title} by {self.user}' if self.user else f'Comment on {self.post.title} from {self.ip_address}'

    @staticmethod
    def validate_ip(ip_address):
        """ Method to validate that the IP address has not commented more than 3 times within 10 minutes """
        last_3_comments = Comment.objects.filter(
            ip_address=ip_address,
            created_at__gte=timezone.now() - timezone.timedelta(minutes=10)
        )
        if last_3_comments.count() >= 3:
            return False
        return True
