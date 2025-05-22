from rest_framework.permissions import BasePermission


class IsVerified(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_verified


class IsCompleted(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_verified and request.user.is_completed


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.email in [
            "amirhsnsouri@gmail.com",
            "saeed.forati.k@gmail.com",
        ]


# class hasTeam(BasePermission):
#     def has_permission(self, request, view):
#         return (
#             request.user
#             and request.user.is_verified
#             and request.user.is_completed
#             and request.user.has_team
#         )
