from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import RegisterSerializer
from .serializers import LoginSerializer

from rest_framework.permissions import IsAuthenticated
from .serializers import ProfileSerializer

from .serializers import ChangePasswordSerializer

from .serializers import LogoutSerializer
from .serializers import PasswordResetSerializer
from .serializers import PasswordResetConfirmSerializer

from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str

from .tokens import email_verification_token
from .models import User

from rest_framework.permissions import IsAdminUser

class RegisterView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(
            data = request.data
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                {
                    "message": "User created successfully"
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(
            data = request.data
        )

        if serializer.is_valid():
            return Response(
                serializer.validated_data,
                status = status.HTTP_200_OK
            )
        
        return Response(
            serializer.errors,
            status = status.HTTP_400_BAD_REQUEST
        )




class ProfileView(APIView):

    permission_classes = [
        IsAuthenticated
    ]


    def get(self, request):

        serializer = ProfileSerializer(
            request.user
        )

        return Response(
            serializer.data
        )


    def put(self, request):

        serializer = ProfileSerializer(
            request.user,
            data=request.data
        )


        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data
            )


        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class ChangePasswordView(APIView):

    permission_classes = [
        IsAuthenticated
    ]


    def post(self, request):

        serializer = ChangePasswordSerializer(
            data=request.data,
            context={
                "request": request
            }
        )


        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message": "Password changed successfully"
                }
            )


        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )




class LogoutView(APIView):

    permission_classes = [
        IsAuthenticated
    ]


    def post(self, request):

        serializer = LogoutSerializer(
            data=request.data
        )


        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message": "Logout successful"
                }
            )


        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )




class PasswordResetView(APIView):

    def post(self, request):

        serializer = PasswordResetSerializer(
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message": "Password reset email sent."
                }
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )




class PasswordResetConfirmView(APIView):

    def post(self, request):

        serializer = PasswordResetConfirmSerializer(
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message": "Password reset successful."
                }
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )




class VerifyEmailView(APIView):

    def get(self, request):

        uid = request.query_params.get("uid")
        token = request.query_params.get("token")

        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)

        except Exception:
            return Response(
                {"detail": "Invalid verification link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not email_verification_token.check_token(user, token):
            return Response(
                {"detail": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.is_verified = True
        user.save()

        return Response(
            {"message": "Email verified successfully."},
            status=status.HTTP_200_OK,
        )




class UserListView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        users = User.objects.all()

        serializer = ProfileSerializer(
            users,
            many=True
        )

        return Response(serializer.data)