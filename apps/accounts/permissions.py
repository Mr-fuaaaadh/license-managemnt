from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import AccessMixin

class DistributorRequiredMixin:
    """Allows only DISTRIBUTOR users"""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if request.user.role != "DISTRIBUTOR":
            raise PermissionDenied("You are not allowed to access this page.")

        return super().dispatch(request, *args, **kwargs)


class OEMOrDistributorRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied

        if request.user.role not in ["OEM", "DISTRIBUTOR"]:
            raise PermissionDenied("You are not allowed to manage licenses")

        return super().dispatch(request, *args, **kwargs)



class DistributorOrPartnersRequiredMixin(AccessMixin):

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if request.user.role not in ["PARTNER", "DISTRIBUTOR", "CUSTOMER"]:
            raise PermissionDenied("You are not allowed to access this page.")

        return super().dispatch(request, *args, **kwargs)
