from django.db import models
from myapp.models import *
from django.db.models import Sum

# Create your models here.
class Tools_for_rent(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    toolname = models.CharField(max_length=50, blank=True, null=True)
    tooldescription = models.TextField(max_length=150, blank=True, null=True)
    toolfeatures = models.TextField(max_length=150, blank=True, null=True)
    toolprice = models.FloatField(blank=True, null=True)
    toolimage = models.ImageField(upload_to='tool_image', blank=True, null=True)
    date_time = models.DateTimeField(auto_now_add=True)
    total_quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.toolname

    # ✅ Correct availability check method
    def available_quantity(self, start_date, end_date):
        overlapping_bookings = Booking_request.objects.filter(
            tool=self,
            status__in=['approved', 'paid'],  # only confirmed bookings
            date_from__lte=end_date,
            date_to__gte=start_date
        )

        booked = overlapping_bookings.aggregate(total=Sum('quantity'))['total'] or 0

        return self.total_quantity - booked
    def __str__(self):
        return self.toolname
    
    def available_quantity(self, start_date, end_date):
        """
        Calculates how many units are available for the given date range.
        Only approved, paid, or pending bookings are counted as “reserved”.
        Rejected or cancelled bookings don’t reduce stock.
        """
        overlapping_bookings = Booking_request.objects.filter(
            tool=self,
            status__in=['pending', 'approved', 'paid'],  # pending also reserved
            date_from__lte=end_date,
            date_to__gte=start_date
        )

        booked = overlapping_bookings.aggregate(
            total=Sum('quantity')
        )['total'] or 0

        return self.total_quantity - booked
        
class Booking_request(models.Model):
    renter=models.ForeignKey(User,on_delete=models.CASCADE)
    tool=models.ForeignKey(Tools_for_rent,on_delete=models.CASCADE)
    date_from=models.DateField()
    date_to=models.DateField()
    contactnumber=models.CharField(max_length=10,blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    message=models.TextField(max_length=150,blank=True,null=True)
    STATUS_CHOICES = [
        ('pending', 'Pending'),      # Default when a user sends a booking request
        ('approved', 'Approved'),    # When the owner accepts
        ('rejected', 'Rejected'),    # When the owner rejects
        ('paid', 'Paid'),            # When the renter completes payment
        ('completed', 'Completed'),  # When the rental period ends
    ]
    status = models.CharField(max_length=10,choices=STATUS_CHOICES,default='pending')
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.tool.toolname} booked by {self.renter.username} ({self.status})"

    
    