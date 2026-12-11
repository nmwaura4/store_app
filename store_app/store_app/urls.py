"""
URL configuration for store_app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from store_app.views import (
    dashboard,
    departments,
    home,
    orders,
    report,
    stocks,
    suppliers,
    users,
    login_view,
    logout_view,
    profile_view,
    register_view,
    update_order_status,
)

urlpatterns = [
    path('', home, name='home'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),
    path('profile/', profile_view, name='profile'),
    path('items/', home, name='items'),
    path('dashboard/', dashboard, name='dashboard'),
    path('orders/', orders, name='orders'),
    path('departments/', departments, name='departments'),
    path('suppliers/', suppliers, name='suppliers'),
    path('users/', users, name='users'),
    path('stocks/', stocks, name='stocks'),
    path('report/', report, name='report'),
    path('admin/', admin.site.urls),
    path('api/', include('store_app.urls')),  # Include the URLs from the store_app application
    path('api-auth/', include('rest_framework.urls')),  # Include the URLs for the Django REST Framework's login and logout views
    path('orders/<int:order_id>/status/', update_order_status, name='update_order_status'),
]
