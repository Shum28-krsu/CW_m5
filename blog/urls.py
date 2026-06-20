from django.urls import path

from .views import PostListAPIView
from .views import PostDetailAPIView
from .views import PostCommentsAPIView
from .views import CommentDetailAPIView

urlpatterns = [
    path('posts/', PostListAPIView.as_view()),
    path('posts/<int:id>/', PostDetailAPIView.as_view()),
    path('posts/<int:id>/comments/', PostCommentsAPIView.as_view()),

    path('comments/<int:id>/', CommentDetailAPIView.as_view()),
]
