from django.db.models import Count
from django.db.models import Q
from django.shortcuts import get_object_or_404

from drf_spectacular.utils import extend_schema
from drf_spectacular.utils import extend_schema_view

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.pagination import PageNumberPagination
from rest_framework import status

from . import models
from . import serializers
from .permissions import IsAuthorOrReadOnly


@extend_schema_view(
    get=extend_schema(
        summary="Список постов",
        description="Гостям доступны только опубликованные посты. Авторизованным — ещё и свои неопубликованные.",
        responses=serializers.PostListSerializer,
    ),
    post=extend_schema(
        summary="Создать пост",
        description="Доступно только авторизованным пользователям. Автором становится текущий пользователь.",
        request=serializers.PostDetailSerializer,
        responses=serializers.PostDetailSerializer,
    ),
)
class PostListAPIView(APIView):
    """
    GET  /api/v1/posts/  - список опубликованных постов (доступно всем, с пагинацией)
    POST /api/v1/posts/  - создание поста (только авторизованный пользователь)
    """

    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = PageNumberPagination

    def get(self, request):
        posts = models.Post.objects.select_related(
            'author'
        ).annotate(
            comments_count=Count('comments')
        ).order_by('-created_at')

        if not request.user.is_authenticated:
            posts = posts.filter(is_published=True)
        else:
            posts = posts.filter(
                Q(is_published=True) | Q(author=request.user)
            )

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(posts, request)

        data = serializers.PostListSerializer(page, many=True).data

        return paginator.get_paginated_response(data)

    def post(self, request):
        serializer = serializers.PostDetailSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)
        post = serializer.save(author=request.user)

        return Response(
            data=serializers.PostDetailSerializer(post).data,
            status=status.HTTP_201_CREATED
        )


@extend_schema_view(
    get=extend_schema(
        summary="Детали поста",
        responses=serializers.PostDetailSerializer,
    ),
    put=extend_schema(
        summary="Редактировать пост",
        description="Только автор поста.",
        request=serializers.PostDetailSerializer,
        responses=serializers.PostDetailSerializer,
    ),
    delete=extend_schema(
        summary="Удалить пост",
        description="Только автор поста.",
    ),
)
class PostDetailAPIView(APIView):
    """
    GET    /api/v1/posts/{id}/  - подробная информация о посте
    PUT    /api/v1/posts/{id}/  - редактирование (только автор)
    DELETE /api/v1/posts/{id}/  - удаление (только автор)
    """

    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_object(self, id):
        post = get_object_or_404(
            models.Post.objects.select_related('author').prefetch_related('comments__author'),
            id=id
        )

        self.check_object_permissions(self.request, post)

        return post

    def get(self, request, id):
        post = self.get_object(id)

        if not post.is_published and post.author_id != request.user.id:
            return Response(
                {"error": "Post not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        data = serializers.PostDetailSerializer(post).data

        return Response(data=data)

    def put(self, request, id):
        post = self.get_object(id)

        serializer = serializers.PostDetailSerializer(
            post,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(data=serializer.data)

    def delete(self, request, id):
        post = self.get_object(id)
        post.delete()

        return Response(
            {"message": "Post deleted"},
            status=status.HTTP_204_NO_CONTENT
        )


@extend_schema_view(
    get=extend_schema(
        summary="Список комментариев к посту",
        responses=serializers.CommentSerializer,
    ),
    post=extend_schema(
        summary="Добавить комментарий",
        description="Доступно только авторизованным пользователям.",
        request=serializers.CommentSerializer,
        responses=serializers.CommentSerializer,
    ),
)
class PostCommentsAPIView(APIView):
    """
    GET  /api/v1/posts/{id}/comments/  - список комментариев к посту
    POST /api/v1/posts/{id}/comments/  - добавить комментарий (только авторизованный)
    """

    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = PageNumberPagination

    def get_post(self, id):
        return get_object_or_404(models.Post, id=id)

    def get(self, request, id):
        post = self.get_post(id)

        comments = post.comments.select_related('author').filter(
            is_approved=True
        )

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(comments, request)

        data = serializers.CommentSerializer(page, many=True).data

        return paginator.get_paginated_response(data)

    def post(self, request, id):
        post = self.get_post(id)

        serializer = serializers.CommentSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)
        comment = serializer.save(author=request.user, post=post)

        return Response(
            data=serializers.CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED
        )


@extend_schema_view(
    put=extend_schema(
        summary="Редактировать комментарий",
        description="Только автор комментария.",
        request=serializers.CommentSerializer,
        responses=serializers.CommentSerializer,
    ),
    delete=extend_schema(
        summary="Удалить комментарий",
        description="Только автор комментария.",
    ),
)
class CommentDetailAPIView(APIView):
    """
    PUT    /api/v1/comments/{id}/  - редактирование комментария (только автор)
    DELETE /api/v1/comments/{id}/  - удаление комментария (только автор)
    """

    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]

    def get_object(self, id):
        comment = get_object_or_404(models.Comment, id=id)
        self.check_object_permissions(self.request, comment)

        return comment

    def put(self, request, id):
        comment = self.get_object(id)

        serializer = serializers.CommentSerializer(
            comment,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(data=serializer.data)

    def delete(self, request, id):
        comment = self.get_object(id)
        comment.delete()

        return Response(
            {"message": "Comment deleted"},
            status=status.HTTP_204_NO_CONTENT
        )
