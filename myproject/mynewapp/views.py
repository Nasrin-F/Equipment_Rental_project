from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Tools_for_rent, Booking_request
from django.db import transaction
from django.http import JsonResponse
import json
from django.views.decorators.csrf import csrf_exempt
import random



# ----------------------------
# User Profile & Dashboard
# ----------------------------

@login_required(login_url='myapp:login')
def profile(request):
    return render(request, 'rentalmain/myprofile.html')


@login_required(login_url='myapp:login')
def dashboard(request):
    return render(request, 'rentalmain/onrentdashboard.html')


# ----------------------------
# Tools Owned by User
# ----------------------------

@login_required(login_url='myapp:login')
def on_rent(request):
    my_tools = Tools_for_rent.objects.filter(user=request.user)
    return render(request, 'rentalmain/on_rent.html', {'tools': my_tools})


# ----------------------------
# Rented Tools (for renter)
# ----------------------------

@login_required(login_url='myapp:login')
def rented_tools(request):
    return render(request, 'rentalmain/rented_tools.html')


# ----------------------------
# Listing Page
# ----------------------------

def listing(request):
    query = request.GET.get('q', '')  # this gets the selected tool
    tools = Tools_for_rent.objects.all()

    if request.user.is_authenticated:
        tools = tools.exclude(user=request.user)

    if query:
        tools = tools.filter(toolname__icontains=query)  # filters by the search

    return render(request, 'rentalmain/listing.html', {
        'tools': tools,
        'query': query
    })


# ----------------------------
# Tool Detail Page
# ----------------------------
def tool_view(request, tool_id):
    tool = get_object_or_404(Tools_for_rent, id=tool_id)

    similar_tools = Tools_for_rent.objects.filter(
        toolname=tool.toolname
    ).exclude(id=tool.id)

    # Show total quantity here, don't check dates yet
    available_quantity = tool.total_quantity

    return render(request, 'rentalmain/tool_details.html', {
        'tool': tool,
        'similar_tools': similar_tools,
        'available_quantity': available_quantity
    })


# ----------------------------
# Add Tool
# ----------------------------

@login_required(login_url='myapp:login')
def addtoolsonrent(request):
    if request.method == 'POST':
        Tools_for_rent.objects.create(
        user=request.user,
        toolname=request.POST.get('toolname'),
        tooldescription=request.POST.get('tooldescription'),
        toolfeatures=request.POST.get('toolfeatures'),
        toolprice=request.POST.get('toolprice'),
        toolimage=request.FILES.get('toolimage'),
        category=request.POST.get('category'),
        total_quantity=request.POST.get('total_quantity')  # ✅ ADD THIS
)
        messages.success(request, "Tool added successfully!")

    return redirect('mynewapp:onrent')


# ----------------------------
# Edit Tool
# ----------------------------

@login_required(login_url='myapp:login')
def edittool(request, tool_id):
    tool = get_object_or_404(Tools_for_rent, id=tool_id, user=request.user)

    if request.method == 'POST':
        tool.toolname = request.POST.get('tool_name')
        tool.tooldescription = request.POST.get('tool_desc')
        tool.toolfeatures = request.POST.get('tool_feat')
        tool.toolprice = request.POST.get('tool_price')
        tool.total_quantity = int(request.POST.get('total_quantity',1))

        tool_img = request.FILES.get('tool_img')
        if tool_img:
            tool.toolimage = tool_img

        tool.save()
        messages.success(request, "Tool updated successfully!")

    return redirect('mynewapp:onrent')


# ----------------------------
# Delete Tool
# ----------------------------

@login_required(login_url='myapp:login')
def deletetool(request, tool_id):
    tool = get_object_or_404(Tools_for_rent, id=tool_id, user=request.user)
    tool.delete()
    messages.success(request, "Tool deleted successfully!")
    return redirect('mynewapp:onrent')


# ----------------------------
# Book a Tool
# ----------------------------

@login_required(login_url='mynewapp:login')
def booktool(request, tool_id):
    tool = get_object_or_404(Tools_for_rent, id=tool_id)

    if request.method == "POST":
        date_from = request.POST.get('date_from')
        date_to = request.POST.get('date_to')
        quantity = int(request.POST.get('quantity', 1))

        # Check availability for the selected dates
        available = tool.available_quantity(date_from, date_to)

        if available < quantity:
            messages.error(request, f"Only {available} unit(s) available for the selected dates.")
            return redirect('mynewapp:toolview', tool_id=tool.id)

        Booking_request.objects.create(
            renter=request.user,
            tool=tool,
            date_from=date_from,
            date_to=date_to,
            quantity=quantity,
            contactnumber=request.POST.get('contactnumber'),
            message=request.POST.get('message'),
            status='pending'
        )

        messages.success(request, "Booking request sent successfully!")
        return redirect('mynewapp:mybookings')

    return render(request, 'rentalmain/booking_tool.html', {'tool': tool})

@login_required(login_url='myapp:login')
def add_to_cart(request, tool_id):
    tool = get_object_or_404(Tools_for_rent, id=tool_id)

    quantity = int(request.POST.get('quantity', 1))

    # ✅ Server-side stock validation
    if quantity < 1:
        messages.error(request, "Quantity must be at least 1.")
        return redirect('mynewapp:toolview', tool_id=tool.id)

    if quantity > tool.total_quantity:
        messages.error(request, f"Only {tool.total_quantity} unit(s) available.")
        return redirect('mynewapp:toolview', tool_id=tool.id)

    cart = request.session.get('cart', {})

    existing_qty = cart.get(str(tool_id), 0)

    # Prevent exceeding stock when already in cart
    if existing_qty + quantity > tool.total_quantity:
        messages.error(
            request,
            f"You already have {existing_qty} in cart. Only {tool.total_quantity} available."
        )
        return redirect('mynewapp:toolview', tool_id=tool.id)

    cart[str(tool_id)] = existing_qty + quantity
    request.session['cart'] = cart

    messages.success(request, "Tool added to rental cart.")
    return redirect('mynewapp:toolview', tool_id=tool.id)

@login_required(login_url='myapp:login')
def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0

    for tool_id, quantity in cart.items():
        tool = get_object_or_404(Tools_for_rent, id=tool_id)
        subtotal = tool.toolprice * quantity
        total_price += subtotal

        cart_items.append({
            'tool': tool,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return render(request, 'rentalmain/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })

@login_required(login_url='mynewapp:login')
def remove_from_cart(request, tool_id):
    cart = request.session.get('cart', {})

    if str(tool_id) in cart:
        del cart[str(tool_id)]
        request.session['cart'] = cart
        messages.success(request, "Item removed from cart.")

    return redirect('mynewapp:cart')

def check_availability(request, tool_id):
    tool = get_object_or_404(Tools_for_rent, id=tool_id)
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    quantity = int(request.GET.get('quantity', 1))

    # Use your existing method to calculate availability
    available = tool.available_quantity(date_from, date_to)
    return JsonResponse({'available': available})

@login_required(login_url='mynewapp:login')
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect('mynewapp:cart')

    cart_items = []
    total_price = 0

    for tool_id, quantity in cart.items():
        tool = get_object_or_404(Tools_for_rent, id=tool_id)
        subtotal = tool.toolprice * quantity
        total_price += subtotal

        cart_items.append({
            'tool': tool,
            'quantity': quantity,
            'subtotal': subtotal
        })

    success_message = None

    if request.method == "POST":
        date_from = request.POST.get("date_from")
        date_to = request.POST.get("date_to")
        contactnumber = request.POST.get("contactnumber")

        # Check availability
        for item in cart_items:
            tool = item['tool']
            quantity = item['quantity']
            available = tool.available_quantity(date_from, date_to)

            if available < quantity:
                messages.error(
                    request,
                    f"{tool.toolname} has only {available} unit(s) available for selected dates."
                )
                return redirect('mynewapp:checkout')

        # Create bookings
        for item in cart_items:
            Booking_request.objects.create(
                renter=request.user,
                tool=item['tool'],
                date_from=date_from,
                date_to=date_to,
                quantity=item['quantity'],
                contactnumber=contactnumber,
                status='pending'
            )

        # Clear cart
        request.session['cart'] = {}

        messages.success(request, "Booking requests sent successfully!")
        return redirect('mynewapp:mybookings')
        # Render page with success message, then redirect via JS

    return render(request, 'rentalmain/checkout.html', {
        'cart_items': cart_items,
        'total_price': total_price,
        'success_message': success_message
    })
@login_required(login_url='mynewapp:login')
def update_cart(request, tool_id, action):
    """
    Updates the quantity of a tool in the session cart.
    - action: 'increase' or 'decrease'
    """
    cart = request.session.get('cart', {})
    tool_id_str = str(tool_id)

    if tool_id_str not in cart:
        messages.error(request, "Tool not in cart.")
        return redirect('mynewapp:cart')

    tool = get_object_or_404(Tools_for_rent, id=tool_id)

    if action == 'increase':
        current_qty = cart[tool_id_str]
        # Use only total_quantity here, since dates not selected in cart
        if current_qty < tool.total_quantity:
            cart[tool_id_str] += 1
        else:
            messages.error(request, f"Only {tool.total_quantity} unit(s) available.")
    elif action == 'decrease':
        if cart[tool_id_str] > 1:
            cart[tool_id_str] -= 1
        else:
            # Remove item if quantity goes to 0
            del cart[tool_id_str]
            messages.info(request, f"{tool.toolname} removed from cart.")
    else:
        messages.error(request, "Invalid action.")

    request.session['cart'] = cart
    return redirect('mynewapp:cart')
# ----------------------------
# My Bookings (Renter)
# ----------------------------

@login_required(login_url='myapp:login')
def mybookings(request):
    bookings = Booking_request.objects.filter(
        renter=request.user
    ).order_by('-created_at')

    for booking in bookings:
        days = (booking.date_to - booking.date_from).days + 1
        booking.total_price = days * booking.tool.toolprice

    return render(request, 'rentalmain/mybookings.html', {
        'bookings': bookings
    })




# ----------------------------
# Owner Booking Requests
# ----------------------------

@login_required(login_url='myapp:login')
def owner_request(request):
    bookings = Booking_request.objects.filter(
        tool__user=request.user
    ).order_by('-created_at')

    for booking in bookings:
        days = (booking.date_to - booking.date_from).days + 1
        booking.total_price = days * booking.tool.toolprice

    return render(request, 'rentalmain/owner_booking_request.html', {
        'bookings': bookings
    })


# ----------------------------
# Update Booking Status
# ----------------------------

@login_required(login_url='myapp:login')
def update_booking(request, booking_id, action):
    booking = get_object_or_404(Booking_request, id=booking_id)
    action = action.lower()

    # OWNER APPROVES
    if booking.tool.user == request.user and action == 'approved':

        with transaction.atomic():
            available = booking.tool.available_quantity(
                booking.date_from,
                booking.date_to
            )

            if available < booking.quantity:
                messages.error(request, "Not enough stock available.")
                return redirect('mynewapp:owner_request')

            booking.status = 'approved'
            booking.save()

        return redirect('mynewapp:owner_request')

    # OWNER REJECTS
    elif booking.tool.user == request.user and action == 'rejected':
        booking.status = 'rejected'
        booking.save()
        return redirect('mynewapp:owner_request')

    # RENTER ACTIONS
    elif booking.renter == request.user and action in ['paid', 'cancelled']:
        booking.status = action
        booking.save()
        return redirect('mynewapp:mybookings')

    messages.error(request, "Invalid action.")
    return redirect('mynewapp:dashboard')


# ----------------------------
# View Receipt
# ----------------------------

@login_required(login_url='myapp:login')
def view_receipt(request, booking_id):
    booking = get_object_or_404(
        Booking_request,
        id=booking_id,
        status='paid'
    )

    # Only renter or owner can view
    if booking.renter != request.user and booking.tool.user != request.user:
        messages.error(request, "Not allowed.")
        return redirect('mynewapp:mybookings')

    days = (booking.date_to - booking.date_from).days + 1
    total_price = days * booking.tool.toolprice
    platform_fee = total_price * 0.05
    owner_earning = total_price - platform_fee

    context = {
        'booking': booking,
        'days': days,
        'total_price': total_price,
        'platform_fee': round(platform_fee, 2),
        'owner_earning': round(owner_earning, 2),
        'is_owner': booking.tool.user == request.user,  # ⭐ IMPORTANT
    }

    return render(request, 'rentalmain/receipt.html', context)


@login_required(login_url='mynewapp:login')
@csrf_exempt
def ai_negotiation(request):

    if request.method == "POST":

        data = json.loads(request.body)

        message = data.get("message","").lower()
        rental_days = int(data.get("rental_days",0))

        cart = request.session.get('cart',{})
        total_qty = sum(cart.values())

        discount = 0
        reply = "Let me see what I can do."

        # Long rental discounts

        if rental_days >= 90:
            discount = 15
            reply = f"For {rental_days} days rental, I can offer 15% discount."

        elif rental_days >= 60:
            discount = 10
            reply = f"For {rental_days} days rental, I can offer 10% discount."

        elif rental_days >= 30:
            discount = 5
            reply = f"Since you're renting for {rental_days} days, I can give 5% discount."

        # Bulk tools discount

        if total_qty >= 5:
            discount = max(discount,10)
            reply = f"You are renting {total_qty} tools. I can offer a 10% bulk discount."

        return JsonResponse({
            "reply": reply,
            "discount": discount
        })
    
    from django.shortcuts import render
from .models import Tools_for_rent

