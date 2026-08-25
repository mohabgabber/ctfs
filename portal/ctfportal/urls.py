from django.urls import path

from training import views


urlpatterns = [
    path("", views.home, name="home"),
    path("health", views.health, name="health"),
    path("api/products", views.product_search, name="product-search"),
    path("invoice/<int:invoice_id>", views.invoice, name="invoice"),
]
