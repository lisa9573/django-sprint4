
from django.db.models import Count
from django.utils import timezone

from .models import Post


def get_published_posts(queryset=None):
    if queryset is None:
        queryset = Post.objects.all()

    return queryset.filter(
        pub_date__lte=timezone.now(),
        is_published=True,
        category__is_published=True,
    ).select_related(
        'author',
        'category',
        'location',
    ).annotate(
        comment_count=Count('comments'),
    ).order_by(
        '-pub_date',
    )
