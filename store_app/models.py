from django.db import models
from django.conf import settings


class Item(models.Model):
    item_name = models.CharField(max_length=100)
    quantity = models.IntegerField()
    item_description = models.CharField(max_length=255, null=True, blank=True)
    item_category = models.CharField(max_length=100, null=True, blank=True)
    item_size = models.CharField(max_length=50, null=True, blank=True)
    department = models.ForeignKey(
        "department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="items",
    )

    def __str__(self):
        return f"Item(name={self.item_name}, quantity={self.quantity})"


class Order(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_SUPPLIED = "supplied"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved by Procurement"),
        (STATUS_SUPPLIED, "Supplied - Waiting Collection"),
        (STATUS_CANCELLED, "Cancelled"),
    )

    item_name = models.CharField(max_length=100)
    quantity = models.IntegerField()
    item_description = models.CharField(max_length=255, null=True, blank=True)
    item_category = models.CharField(max_length=100, null=True, blank=True)
    item_size = models.CharField(max_length=50, null=True, blank=True)
    department = models.ForeignKey(
        "department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_orders",
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order(item_name={self.item_name}, quantity={self.quantity})"


class supplier(models.Model):
    supplier_name = models.CharField(max_length=100)
    contact_info = models.CharField(max_length=255, null=True, blank=True)
    contact_email = models.EmailField(null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Supplier(name={self.supplier_name}, contact_info={self.contact_info}, contact_email={self.contact_email}, date_added={self.date_added})"


class user(models.Model):
    auth_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="store_profile",
    )
    username = models.CharField(max_length=100)
    department = models.CharField(max_length=100, null=True, blank=True)
    designation = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    password = models.CharField(max_length=100)

    def __str__(self):
        return f"User(username={self.username}, email={self.email}, department={self.department}, designation={self.designation})"


class department(models.Model):
    department_name = models.CharField(max_length=100)
    department_code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return f"{self.department_name} ({self.department_code})"


class stock(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    last_updated = models.DateTimeField(auto_now=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Stock(item={self.item.item_name}, quantity={self.quantity}, last_updated={self.last_updated})"