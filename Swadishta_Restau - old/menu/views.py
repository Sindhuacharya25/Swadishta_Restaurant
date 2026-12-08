from django.shortcuts import render
from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, MenuItem
from .serializers import CategorySerializer, MenuItemSerializer
from users.permissions import IsManager


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]           # anyone can view categories
        return [IsManager()]              # only manager can add


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsManager]      # only manager can edit/delete


class MenuItemListCreateView(generics.ListCreateAPIView):
    serializer_class = MenuItemSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter,
                       filters.OrderingFilter]
    filterset_fields = ['category', 'is_available']   # ?category=1&is_available=true
    search_fields = ['name', 'description']            # ?search=paneer
    ordering_fields = ['price', 'name']                # ?ordering=price
    ordering = ['name']                                # default order

    def get_queryset(self):
        queryset = MenuItem.objects.select_related('category')
        # ORM lookup: filter by max price
        max_price = self.request.query_params.get('max_price')
        min_price = self.request.query_params.get('min_price')
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        return queryset

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]           # anyone can view menu
        return [IsManager()]              # only manager can add items


class MenuItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.select_related('category')
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsManager()]
# Create your views here.
