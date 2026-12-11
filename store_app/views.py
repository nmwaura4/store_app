from rest_framework import viewsets
from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from .forms import DepartmentForm, ItemForm, OrderForm, ProfileForm, RegistrationForm
from .models import Item, Order, department, stock, supplier, user
from .serializer import (
    DepartmentSerializer,
    ItemSerializer,
    OrderSerializer,
    StockSerializer,
    SupplierSerializer,
    UserSerializer,
)
from rest_framework.exceptions import PermissionDenied


@login_required
def home(request):
    form = ItemForm(request.POST or None)
    can_manage_items = can_view_all_requisitions(request.user)

    if request.method == "POST":
        if not can_manage_items:
            messages.error(request, "Only administrators and Procurement staff can add inventory items.")
            return redirect("items")

        if form.is_valid():
            form.save()
            messages.success(request, "Item added to inventory.")
            return redirect("items")
        messages.error(request, "Please correct the errors below.")

    department_list = department.objects.all().order_by("department_name")
    item_queryset = Item.objects.select_related("department").all().order_by("item_name")

    if not can_manage_items:
        profile = getattr(request.user, "store_profile", None)
        profile_department = profile.department if profile else ""

        if profile_department:
            item_queryset = item_queryset.filter(
                department__department_name=profile_department
            )
        else:
            item_queryset = Item.objects.none()

    return render(request, "items.html", {
        "items": item_queryset,
        "departments": department_list,
        "form": form,
        "can_manage_items": can_manage_items,
        "selected_department": profile_department if 'profile_department' in locals() else "",
        "require_department_selection": False,
    })


@login_required
def orders(request):
    form = OrderForm(request.POST or None, user=request.user)
    if request.method == "POST":
        if form.is_valid():
            placed_order = form.save(commit=False)
            placed_order.created_by = request.user

            profile = getattr(request.user, "store_profile", None)
            if not can_view_all_requisitions(request.user) and profile:
                placed_order.department = department.objects.filter(
                    department_name=profile.department
                ).first() or placed_order.department

            placed_order.save()
            messages.success(request, "Order placed successfully.")
            return redirect("orders")
        messages.error(request, "Please correct the errors below.")

    order_queryset = Order.objects.select_related("department", "created_by").all()
    if not can_view_all_requisitions(request.user):
        profile = getattr(request.user, "store_profile", None)
        if profile:
            order_queryset = order_queryset.filter(
                created_by=request.user,
                department__department_name=profile.department,
                status__in=(
                    Order.STATUS_PENDING,
                    Order.STATUS_APPROVED,
                    Order.STATUS_SUPPLIED,
                    Order.STATUS_CANCELLED,
                ),
            )

    return render(request, "Orders.html", {
        "orders": order_queryset.order_by("item_name"),
        "form": form,
        "departments": department.objects.all().order_by("department_name"),
        "items": Item.objects.all().order_by("item_name"),
        "can_manage_requisitions": is_procurement_user(request.user),
        "order_status_choices": Order.STATUS_CHOICES,
    })


@login_required
def departments(request):
    if not is_procurement_user(request.user):
        messages.error(request, "Only administrators and Procurement staff can manage departments.")
        return redirect("dashboard")

    form = DepartmentForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Department added successfully.")
            return redirect("departments")
        messages.error(request, "Please correct the errors below.")

    return render(request, "Departments.html", {
        "departments": department.objects.all().order_by("department_name"),
        "form": form,
    })


def suppliers(request):
    return render(request, "Supplier.html", {"suppliers": supplier.objects.all().order_by("supplier_name")})


@login_required
@user_passes_test(lambda auth_user: auth_user.is_staff)
def users(request):
    return render(request, "Users.html", {"users": user.objects.select_related("auth_user").all().order_by("username")})


def stocks(request):
    return render(request, "Stocks.html", {"stocks": stock.objects.select_related("item").all().order_by("item__item_name")})


@login_required
def dashboard(request):
    items = Item.objects.select_related("department").all()
    visible_orders = Order.objects.all()
    visible_departments = department.objects.all().order_by("department_name")

    if not can_view_all_requisitions(request.user):
        profile = getattr(request.user, "store_profile", None)
        profile_department = profile.department if profile else ""

        if profile_department:
            items = items.filter(department__department_name=profile_department)
            visible_orders = visible_orders.filter(
                created_by=request.user,
                department__department_name=profile_department,
                status__in=(
                    Order.STATUS_PENDING,
                    Order.STATUS_APPROVED,
                    Order.STATUS_SUPPLIED,
                    Order.STATUS_CANCELLED,
                ),
            )
            visible_departments = visible_departments.filter(
                department_name=profile_department
            )
        else:
            items = Item.objects.none()
            visible_orders = Order.objects.none()
            visible_departments = department.objects.none()

    context = {
        "item_count": items.count(),
        "order_count": visible_orders.count(),
        "supplier_count": supplier.objects.count(),
        "low_stock_count": items.filter(quantity__lte=5).count(),
        "recent_items": items.order_by("-id")[:5],
        "department_count": visible_departments.count(),
        "departments": visible_departments,
    }
    return render(request, "Dashbord.Html", context)


@login_required
def report(request):
    items = Item.objects.select_related("department").order_by("item_name").distinct()
    visible_orders = Order.objects.select_related("department", "created_by").order_by("item_name").distinct()

    if not can_view_all_requisitions(request.user):
        profile = getattr(request.user, "store_profile", None)
        profile_department = profile.department if profile else ""

        if profile_department:
            items = items.filter(department__department_name=profile_department)
            visible_orders = visible_orders.filter(
                created_by=request.user,
                department__department_name=profile_department,
                status__in=(
                    Order.STATUS_PENDING,
                    Order.STATUS_APPROVED,
                    Order.STATUS_SUPPLIED,
                    Order.STATUS_CANCELLED,
                ),
            )
        else:
            items = Item.objects.none()
            visible_orders = Order.objects.none()

    return render(request, "Report.html", {
        "items": items,
        "orders": visible_orders,
        "item_count": items.count(),
        "total_units": sum(items.values_list("quantity", flat=True)),
        "low_stock_count": items.filter(quantity__lte=5).count(),
        "order_count": visible_orders.count(),
        "generated_at": timezone.localtime(),
    })


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        authenticated_user = authenticate(request, username=username, password=password)
        if authenticated_user is not None:
            login(request, authenticated_user)
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")
    return render(request, "Login.html")


def register_view(request):
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        auth_user = form.save(commit=False)
        auth_user.email = form.cleaned_data["email"]
        auth_user.save()
        selected_department = form.cleaned_data["department_name"]
        user.objects.create(
            auth_user=auth_user,
            username=auth_user.username,
            department=selected_department.department_name,
            designation=form.cleaned_data["designation"],
            email=auth_user.email,
            password="",
        )
        login(request, authenticate(request, username=auth_user.username, password=form.cleaned_data["password1"]))
        return redirect("profile")
    return render(request, "Register.html", {"form": form})


@login_required
def profile_view(request):
    profile, _ = user.objects.get_or_create(
        auth_user=request.user,
        defaults={
            "username": request.user.username,
            "email": request.user.email,
            "department": "",
        },
    )
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully.")
        return redirect("profile")

    if request.user.is_superuser:
        account_role = "Administrator"
    elif profile.department and profile.department.strip().lower() == "procurement":
        account_role = "Procurement Staff"
    elif request.user.is_staff:
        account_role = "Staff"
    else:
        account_role = "User"

    return render(request, "Profile.html", {
        "form": form,
        "profile": profile,
        "account_role": account_role,
    })


@login_required
def logout_view(request):
    request.session.pop("selected_department", None)
    logout(request)
    return redirect("login")


def is_administrator(auth_user):
    return bool(auth_user.is_staff or auth_user.is_superuser)


def is_procurement_user(auth_user):
    if is_administrator(auth_user):
        return True
    profile = getattr(auth_user, "store_profile", None)
    return bool(profile and profile.department.strip().lower() == "procurement")


def can_view_all_requisitions(auth_user):
    return is_administrator(auth_user) or is_procurement_user(auth_user)


@login_required
def update_order_status(request, order_id):
    if request.method != "POST":
        return redirect("orders")

    if not is_procurement_user(request.user):
        messages.error(request, "Only Procurement or administrators can update requisitions.")
        return redirect("orders")

    order = get_object_or_404(Order, id=order_id)
    new_status = request.POST.get("status")
    valid_statuses = {choice[0] for choice in Order.STATUS_CHOICES}

    if new_status not in valid_statuses:
        messages.error(request, "Invalid requisition status.")
        return redirect("orders")

    order.status = new_status
    order.updated_by = request.user
    order.save(update_fields=["status", "updated_by", "updated_at"])
    messages.success(request, f"Requisition marked as {order.get_status_display()}.")
    return redirect("orders")


class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer

    def list(self, request, *args, **kwargs):
        accept = request.META.get("HTTP_ACCEPT", "")
        if "text/html" in accept:
            return redirect("items")
        return super().list(request, *args, **kwargs)


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = supplier.objects.all()
    serializer_class = SupplierSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset = user.objects.all()
    serializer_class = UserSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = department.objects.all()
    serializer_class = DepartmentSerializer

    def check_department_permission(self, request):
        if not request.user.is_authenticated or not is_procurement_user(request.user):
            raise PermissionDenied("Only administrators and Procurement staff can manage departments.")

    def create(self, request, *args, **kwargs):
        self.check_department_permission(request)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        self.check_department_permission(request)
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        self.check_department_permission(request)
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        self.check_department_permission(request)
        return super().destroy(request, *args, **kwargs)


class StockViewSet(viewsets.ModelViewSet):
    queryset = stock.objects.all()
    serializer_class = StockSerializer
