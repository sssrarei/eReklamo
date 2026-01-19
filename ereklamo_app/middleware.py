
from django.utils import timezone
from .models import Personnel

class UpdateLastActiveMiddleware:
    """
    Update Personnel.last_active & is_active_now on each request for authenticated users
    (useful to show 'Active now' / 'Xh ago').
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            try:
                p = getattr(user, "personnel", None)
                if p:
                    p.last_active = timezone.now()
                    p.is_active_now = True
                    p.save(update_fields=["last_active", "is_active_now"])
            except Exception:
              
                pass

        return response
