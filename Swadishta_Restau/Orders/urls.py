from django.urls import path
from .views import (
    OrderListCreateView,
    OrderDetailView,
    OrderStatusUpdateView,
    BillCreateView,
    BillDetailView,
)

urlpatterns = [
    path('', OrderListCreateView.as_view(), name='order-list'),
    path('<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/status/', OrderStatusUpdateView.as_view(), name='order-status'),
    path('<int:order_id>/bill/', BillCreateView.as_view(), name='bill-create'),
    #path('<int:order_id>/bill/detail/', BillDetailView.as_view(), name='bill-detail'),
    path('bill/<int:pk>/', BillDetailView.as_view(), name='bill-detail'),  # ← changed
]