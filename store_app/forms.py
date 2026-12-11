from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Item, Order, department, user as StoreUser


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = (
            "item_name",
            "quantity",
            "item_category",
            "item_size",
            "department",
        )
        labels = {
            "department": "Department Raised From",
        }
        widgets = {
            "item_name": forms.TextInput(attrs={"placeholder": "e.g. Cotton shirt"}),
            "quantity": forms.NumberInput(attrs={"min": "0", "step": "1", "placeholder": "0"}),
            "item_category": forms.TextInput(attrs={"placeholder": "e.g. Clothing"}),
            "item_size": forms.TextInput(attrs={"placeholder": "e.g. M, Large"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["department"].queryset = department.objects.all().order_by("department_name")
        self.fields["department"].empty_label = "Select a department"


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = (
            "department",
            "item_name",
            "quantity",
            "item_category",
            "item_size",
        )
        labels = {
            "department": "Department Raised From",
        }
        widgets = {
            "item_name": forms.TextInput(attrs={"placeholder": "Select or enter an item"}),
            "quantity": forms.NumberInput(attrs={"min": "1", "step": "1", "placeholder": "1"}),
            "item_category": forms.TextInput(attrs={"placeholder": "e.g. Safety"}),
            "item_size": forms.TextInput(attrs={"placeholder": "e.g. Small"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        department_queryset = department.objects.all().order_by("department_name")
        if user:
            profile = getattr(user, "store_profile", None)
            is_admin = bool(user.is_staff or user.is_superuser)
            is_procurement = bool(profile and profile.department.strip().lower() == "procurement")
            if not is_admin and not is_procurement and profile and profile.department:
                department_queryset = department_queryset.filter(department_name=profile.department)
        self.fields["department"].queryset = department_queryset
        self.fields["department"].empty_label = "Select a department"

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]
        if quantity < 1:
            raise forms.ValidationError("Quantity must be at least 1.")
        return quantity


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = department
        fields = ("department_name", "department_code")
        widgets = {
            "department_name": forms.TextInput(attrs={"placeholder": "e.g. Procurement"}),
            "department_code": forms.TextInput(attrs={"placeholder": "e.g. PROC", "maxlength": "10"}),
        }


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    department_name = forms.ModelChoiceField(
        queryset=department.objects.all().order_by("department_name"),
        label="Department",
    )
    designation = forms.CharField(max_length=100, required=False)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = StoreUser
        fields = ("department", "designation")
        widgets = {
            "department": forms.TextInput(attrs={"readonly": "readonly"}),
            "designation": forms.TextInput(attrs={"placeholder": "Designation"}),
        }
