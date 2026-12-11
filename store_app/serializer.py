from rest_framework import serializers
from .models import Item, Order, department, stock, supplier, user

class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = supplier
        fields = '__all__'

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = user
        fields = '__all__'
class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = department
        fields = '__all__'
class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = stock
        fields = '__all__'