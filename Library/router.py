from rest_framework.routers import DefaultRouter
from .views import BookView

libraray_router = DefaultRouter()

libraray_router.register(r'book', BookView)