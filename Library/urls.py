from django.urls import path, include
from .router import libraray_router

urlpatterns = [
    path("api/", include(libraray_router.urls))

]