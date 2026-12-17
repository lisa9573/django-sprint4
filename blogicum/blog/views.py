
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm
from .models import Category, Comment, Post
from .utils import get_published_posts

User = get_user_model()


def index(request):
    posts = get_published_posts()
    paginator = Paginator(posts, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'blog/index.html',
        {'page_obj': page_obj},
    )


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )
    posts = get_published_posts(category.posts.all())
    paginator = Paginator(posts, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'blog/category.html',
        {
            'category': category,
            'page_obj': page_obj,
        },
    )


def profile(request, username):
    profile_user = get_object_or_404(
        User,
        username=username,
    )

    posts = profile_user.posts.select_related(
        'author',
        'category',
        'location',
    ).annotate(
        comment_count=Count('comments'),
    ).order_by(
        '-pub_date',
    )

    is_owner = request.user == profile_user

    if not is_owner:
        posts = get_published_posts(posts)

    paginator = Paginator(posts, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'blog/profile.html',
        {
            'profile': profile_user,
            'page_obj': page_obj,
            'is_owner': is_owner,
        },
    )


def post_detail(request, id):
    post = get_object_or_404(
        Post.objects.select_related(
            'author',
            'category',
            'location',
        ),
        pk=id,
    )

    is_owner = request.user == post.author
    is_public = (
        post.is_published
        and post.pub_date <= timezone.now()
        and post.category is not None
        and post.category.is_published
    )

    if not is_owner and not is_public:
        raise Http404

    comments = post.comments.select_related(
        'author',
    ).order_by('created_at')

    return render(
        request,
        'blog/detail.html',
        {
            'post': post,
            'comments': comments,
            'form': CommentForm(),
        },
    )


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if request.method != 'POST':
        return redirect('blog:post_detail', id=post.id)

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', id=post.id)

    comments = post.comments.select_related(
        'author',
    ).order_by('created_at')

    return render(
        request,
        'blog/detail.html',
        {
            'post': post,
            'comments': comments,
            'form': form,
        },
    )


@login_required
def edit_comment(request, post_id, comment_id):
    post = get_object_or_404(Post, pk=post_id)
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post=post,
    )

    if comment.author != request.user:
        return redirect('blog:post_detail', id=post.id)

    form = CommentForm(
        request.POST or None,
        instance=comment,
    )

    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', id=post.id)

    return render(
        request,
        'blog/create.html',
        {
            'form': form,
            'comment': comment,
            'post': post,
        },
    )


@login_required
def delete_comment(request, post_id, comment_id):
    post = get_object_or_404(Post, pk=post_id)
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post=post,
    )

    if comment.author != request.user:
        return redirect('blog:post_detail', id=post.id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', id=post.id)

    return render(
        request,
        'blog/create.html',
        {
            'comment': comment,
            'post': post,
        },
    )


@login_required
def create_post(request):
    form = PostForm(
        request.POST or None,
        request.FILES or None,
    )

    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect(
            'blog:profile',
            username=request.user.username,
        )

    return render(
        request,
        'blog/create.html',
        {'form': form},
    )


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', id=post.id)

    form = PostForm(
        request.POST or None,
        request.FILES or None,
        instance=post,
    )

    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', id=post.id)

    return render(
        request,
        'blog/create.html',
        {'form': form},
    )


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', id=post.id)

    form = PostForm(instance=post)

    if request.method == 'POST':
        post.delete()
        return redirect(
            'blog:profile',
            username=request.user.username,
        )

    return render(
        request,
        'blog/create.html',
        {'form': form},
    )
