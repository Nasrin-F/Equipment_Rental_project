from django.shortcuts import render,redirect
from django.contrib import messages
from . models import *
from django.contrib.auth import login,logout,authenticate
from django.core.mail import send_mail
from django.utils import timezone # for current time
from datetime import timedelta # to add 5 mins
from django.conf import settings
import random

# Create your views here.
def home(request):
    return render(request,'index.html')
def about(request):
    return render(request,'about.html')
def blog(request):
    return render(request,'blog.html')
def testimonials(request):
    return render(request,'testimonials.html')
def contact(request):
    return render(request,'contact.html')
def signup(request):
    if request.method=='POST':
        uname=request.POST.get('username')
        umail=request.POST.get('email')
        upass1=request.POST.get('password1')
        upass2=request.POST.get('password2')
        unum=request.POST.get('mobilenum')
        uadd=request.POST.get('address')
        unation=request.POST.get('nationality')
        if upass1!=upass2:
            messages.error(request,'Passwords do not match')
            return render(request,'signup.html')
        if User.objects.filter(username=uname).exists():
            messages.error(request,'Username already exists')
            return render(request,'signup.html')
        if User.objects.filter(email=umail).exists():
            messages.error(request,'Email already exists')
            return render(request,'signup.html')
        # print(uname,upass1,umail,unum,uadd,unation)
        User.objects.create_user(username=uname,email=umail,password=upass1,mobilenum=unum,address=uadd,nationality=unation)
        return render(request,'login.html')
    return render(request,'signup.html')

def login_view(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        upass = request.POST.get('password')

        user = authenticate(request, username=uname, password=upass)

        if user and user.active:
            login(request, user)   
            messages.success(request, "Sign-in Successful!")
            return redirect('mynewapp:myprofile')
        else:
            messages.error(request, "Invalid username or password!")

    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out Successfully!")
    return redirect('myapp:home')

def verify(request):

    context = {}

    if request.method=='POST':
        uname=request.POST.get('username')
        umail=request.POST.get('email')
        upass1=request.POST.get('password1')
        upass2=request.POST.get('password2')
        unum=request.POST.get('mobilenum')
        uadd=request.POST.get('address')
        unation=request.POST.get('nationality')
        print(uname,umail,upass1,upass2,unum,uadd,unation)
        if upass1!=upass2:
            messages.error(request,'Passwords do not match')
            return render(request,'signup.html')
        if User.objects.filter(username=uname).exists():
            messages.error(request,'Username already exists')
            return render(request,'signup.html')
        if User.objects.filter(email=umail).exists():
            messages.error(request,'Email already exists')
            return render(request,'signup.html')
        otp = random.randint(100000, 999999)
        subject='EquipmentRental - Your Verification Code'
        message=f'Your OTP is {otp}. It is valid for 5 minutes.'
        send_mail(subject,message,settings.EMAIL_HOST_USER,[umail],fail_silently=False)

        # OTP expiry time
        expiry_time = timezone.now() + timedelta(minutes=5)
        user=User.objects.create_user(username=uname,email=umail,password=upass1,mobilenum=unum,address=uadd,nationality=unation,otp=otp,expiry_time=expiry_time,active=False)
        context={
            'user':user
        }

    return render(request, 'verification.html',context)

def confirm_account(request,u_id):
    if request.method == "POST":
        uotp=request.POST.get('otp')
        user=User.objects.get(id=u_id)
        c_otp=user.otp
        if uotp==c_otp:
            if timezone.now()<user.expiry_time:
                context={
                        'user':user
                    }
                return render(request, 'confirmation.html',context)
            else:
                messages.error(request,'Session expired !')
                context={
                        'user':user
                    }

                return render(request, 'verification.html',context)
        else:
            messages.error(request,'Invalid OTP !')
            context={
                    'user':user
                }

            return render(request, 'verification.html',context)


    
    return render(request, 'confirmation.html')

def create_account(request,u_id):
    if request.method == "POST":
        user=User.objects.get(id=u_id)
        user.active=True
        user.save()

        messages.success(request, "Account created successfully!")
        return redirect('myapp:login')
    return redirect('myapp:signup')

def resend_otp(request, u_id):
    user = User.objects.get(id=u_id)

    # Generate a new OTP
    new_otp = random.randint(100000, 999999)
    user.otp = new_otp
    user.expiry_time = timezone.now() + timedelta(minutes=5)
    user.save()

    # Send email
    send_mail(
        subject='EquipmentRental - OTP Verification',
        message=f'Your new OTP is {new_otp}. It is valid for 5 minutes.',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email],
        fail_silently=False
    )

    messages.success(request, "OTP resent successfully!")
    context={
                    'user':user
                }
    return render(request, 'verification.html',context)


    


