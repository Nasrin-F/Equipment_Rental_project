from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from myapp.models import User
from mynewapp.models import Tools_for_rent, Booking_request


# =========================
# ADMIN LOGIN
# =========================
def stafflogin(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_staff and user.active:
                login(request, user)
                return redirect('dashboard:mydashboard')
            else:
                messages.error(request, "You are not authorized as admin.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'adminmain/stafflogin.html')


# =========================
# ADMIN DASHBOARD
# =========================
@login_required(login_url='dashboard:stafflogin')
def mydashboard(request):

    # ---- COUNTS ----
    total_users = User.objects.filter(is_staff=False).count()
    total_tools = Tools_for_rent.objects.count()
    total_bookings = Booking_request.objects.count()

    pending_bookings = Booking_request.objects.filter(status='pending').count()
    approved_bookings = Booking_request.objects.filter(status='approved').count()

    paid_bookings_qs = Booking_request.objects.filter(status='paid')
    paid_bookings_count = paid_bookings_qs.count()

    # ---- REVENUE (5%) ----
    total_owner_earning = 0
    for booking in paid_bookings_qs:
        days = (booking.date_to - booking.date_from).days + 1
        total_owner_earning += days * booking.tool.toolprice

    total_revenue = total_owner_earning * 0.05

    # ---- RECENT DATA ----
    recent_bookings = Booking_request.objects.select_related(
        'tool', 'renter'
    ).order_by('-created_at')[:5]

    recent_tools = Tools_for_rent.objects.select_related(
        'user'
    ).order_by('-id')[:6]

    context = {
        'total_users': total_users,
        'total_tools': total_tools,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'approved_bookings': approved_bookings,
        'paid_bookings': paid_bookings_count,
        'total_revenue': round(total_revenue, 2),
        'recent_bookings': recent_bookings,
        'recent_tools': recent_tools,
    }

    return render(request, 'adminmain/mydashboard.html', context)


# =========================
# VIEW USERS
# =========================
@login_required(login_url='dashboard:stafflogin')
def view_users(request):
    users = User.objects.filter(is_staff=False)
    return render(request, 'adminmain/view_users.html', {'users': users})


@login_required(login_url='dashboard:stafflogin')
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id, is_staff=False)
    user.delete()
    messages.success(request, "User deleted successfully.")
    return redirect('dashboard:view_users')


# =========================
# VIEW ALL BOOKINGS
# =========================
@login_required(login_url='dashboard:stafflogin')
def view_bookings(request):
    bookings = Booking_request.objects.select_related(
        'tool', 'tool__user', 'renter'
    ).order_by('-created_at')

    for b in bookings:
        days = (b.date_to - b.date_from).days + 1
        b.total_price = days * b.tool.toolprice

    return render(request, 'adminmain/view_bookings.html', {
        'bookings': bookings
    })


@login_required(login_url='dashboard:stafflogin')
def delete_booking(request, booking_id):
    booking = Booking_request.objects.filter(id=booking_id).first()
    if booking:
        booking.delete()
        messages.success(request, "Booking deleted successfully.")
    return redirect('dashboard:view_bookings')



# ----------------------
# VIEW ALL TOOLS
# ----------------------
@login_required(login_url='dashboard:stafflogin')
def view_tools(request):
    tools = Tools_for_rent.objects.select_related('user').order_by('-id')  # latest first
    return render(request, 'adminmain/view_tools.html', {'tools': tools})


@login_required(login_url='dashboard:stafflogin')
def delete_tool(request, tool_id):
    tool = get_object_or_404(Tools_for_rent, id=tool_id)
    tool.delete()
    messages.success(request, "Tool deleted successfully.")
    return redirect('dashboard:view_tools')

# =========================
# REVENUE REPORT
# =========================
@login_required(login_url='dashboard:stafflogin')
def revenue_report(request):
    paid_bookings = Booking_request.objects.filter(status='paid').select_related('renter', 'tool')

    # Dictionary to store revenue per customer
    customer_revenue = {}

    for booking in paid_bookings:
        customer = booking.renter
        days = (booking.date_to - booking.date_from).days + 1
        total_price = days * booking.tool.toolprice
        platform_cut = total_price * 0.05
        owner_earning = total_price

        if customer not in customer_revenue:
            customer_revenue[customer] = {
                'owner_earning': 0,
                'platform_cut': 0,
                'bookings_count': 0
            }

        customer_revenue[customer]['owner_earning'] += owner_earning
        customer_revenue[customer]['platform_cut'] += platform_cut
        customer_revenue[customer]['bookings_count'] += 1

    # Total platform revenue
    total_platform_revenue = sum(c['platform_cut'] for c in customer_revenue.values())
    total_owner_earning = sum(c['owner_earning'] for c in customer_revenue.values())

    context = {
        'customer_revenue': customer_revenue,
        'total_platform_revenue': round(total_platform_revenue, 2),
        'total_owner_earning': total_owner_earning,
        'paid_bookings_count': paid_bookings.count(),
    }

    return render(request, 'adminmain/revenue_report.html', context)
