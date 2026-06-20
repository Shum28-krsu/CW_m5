from rest_framework import serializers

from users.serializers import UserSerializer

from . import models


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = models.Comment
        fields = [
            'id', 'post', 'author', 'body',
            'is_approved', 'created_at', 'updated_at'
        ]
        read_only_fields = ['post', 'author', 'is_approved']

    def validate_body(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError("Comment is too short")

        return value


class PostListSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    comments_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = models.Post
        fields = [
            'id', 'author', 'title', 'is_published',
            'comments_count', 'created_at', 'updated_at'
        ]


class PostDetailSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = models.Post
        fields = [
            'id', 'author', 'title', 'body', 'is_published',
            'comments', 'created_at', 'updated_at'
        ]

    def validate_title(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError("Title is too short")

        return value

    def validate_body(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError("Body is too short")

        return value
