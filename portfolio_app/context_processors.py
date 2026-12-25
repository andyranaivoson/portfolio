from .models import SiteProfile


def site_profile(request):
    """Rend le profil disponible dans tous les templates sous le nom `profile`."""
    return {"profile": SiteProfile.load()}
