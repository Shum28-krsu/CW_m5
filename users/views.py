from drf_spectacular.utils import extend_schema

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from . import serializers


class RegisterAPIView(APIView):

    permission_classes = []

    @extend_schema(
        summary="Регистрация пользователя",
        request=serializers.RegisterSerializer,
        responses=serializers.UserSerializer,
    )
    def post(self, request):

        serializer = serializers.RegisterSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(
            data=serializers.UserSerializer(user).data,
            status=status.HTTP_201_CREATED
        )
