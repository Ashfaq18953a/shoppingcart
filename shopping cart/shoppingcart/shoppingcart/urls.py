from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),              # Django admin (for you)
    path('', include('store.urls_frontend')),     # HTML pages
    path('api/', include('store.urls_api')),      # API endpoints

]