from rest_framework.routers import DefaultRouter

from django.urls import path

from .views import DepartmentViewSet, ItemViewSet, OrderViewSet, StockViewSet, SupplierViewSet, UserViewSet, home


router = DefaultRouter()
router.register('items', ItemViewSet)
router.register('orders', OrderViewSet)
router.register('suppliers', SupplierViewSet)
router.register('users', UserViewSet)
router.register('departments', DepartmentViewSet)
router.register('stocks', StockViewSet)

urlpatterns = [path("", home, name="home"), *router.urls]