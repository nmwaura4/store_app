from django.contrib import admin

from .models import Item, Order, department, stock, supplier, user


class ItemAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'quantity', 'item_category', 'item_size', 'department')
    search_fields = ('item_name', 'item_category', 'item_size')
    list_filter = ('item_category', 'item_size')


class OrderAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'quantity', 'item_description', 'item_category', 'item_size')
    search_fields = ('item_name', 'item_category', 'item_size')
    list_filter = ('item_category', 'item_size')


class SupplierAdmin(admin.ModelAdmin):
    list_display = ('supplier_name', 'contact_info', 'contact_email', 'date_added')
    search_fields = ('supplier_name', 'contact_info', 'contact_email')
    list_filter = ('date_added',)


class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'department', 'designation', 'email')
    search_fields = ('username', 'department', 'designation', 'email')
    list_filter = ('department', 'designation')
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('department_name', 'department_code')
    search_fields = ('department_name', 'department_code')
    list_filter = ('department_name',)
class StockAdmin(admin.ModelAdmin):
    list_display = ('item', 'quantity', 'last_updated', 'date_added')
    search_fields = ('item__item_name',)
    list_filter = ('last_updated', 'date_added')


admin.site.register(Item, ItemAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(supplier, SupplierAdmin)
admin.site.register(user, UserAdmin)
admin.site.register(department, DepartmentAdmin)
admin.site.register(stock, StockAdmin   )
