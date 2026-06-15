from django.urls import path
from .views import TableListView, BookingListCreateView, BookingDetailView

urlpatterns = [
    path('tables/', TableListView.as_view(), name='table-list'),
    path('', BookingListCreateView.as_view(), name='booking-list'),
    path('<int:pk>/', BookingDetailView.as_view(), name='booking-detail'),
]