from django.contrib.auth.models import User
from django.shortcuts import render
from django.views import View
from django.views.generic import TemplateView
from B2B_App import farmer_urls, farmer_views
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import models
from B2B_App.models import Auction, Farmer_Reg,fixed_auction, Product


class Indexview(TemplateView):
    template_name = 'admin/admin_index.html'


class Farmer_varify(TemplateView):
    template_name = 'admin/farmer_varify.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # ✅ Fetch all farmers (pending, approved, rejected)
        farmers = Farmer_Reg.objects.exclude(status="approved")

        # ✅ Sort: Pending → Approved → Rejected
        farmers = sorted(farmers, key=lambda x: ("pending", "approved", "rejected").index(x.status))

        context["shop"] = farmers  # ✅ Pass to template
        return context


class ApproveView(View):
    def dispatch(self, request, *args, **kwargs):
        farmer_id = request.GET.get('id')
        farmer = get_object_or_404(Farmer_Reg, user_id=farmer_id)
        farmer.status = "approved"
        farmer.save()
        # messages.success(request, "Farmer account approved successfully!")
        return redirect('Farmer_varify') 


class RejectView(View):
    def dispatch(self, request, *args, **kwargs):
        farmer_id = request.GET.get('id')
        farmer = get_object_or_404(Farmer_Reg, user_id=farmer_id)
        farmer.status = "rejected"  # ✅ Keep in database, mark as rejected
        farmer.save()
        # messages.success(request, "Farmer account rejected successfully!")
        return redirect('Farmer_varify') 

class Generate_complaints(TemplateView):
    template_name = 'admin/report.html'

    def post(self, request, *args, **kwargs):


        f = request.POST['f']
        t = request.POST['t']
        print(f)
        print(t)
        host = (fixed_auction.objects.filter(date__lte=f,status='Approved') | fixed_auction.objects.filter(
            date__lte=t,status='Approved'))

        return render(request, 'admin/report1.html', {'g':host})
    
class view_farmer(TemplateView):
    template_name = 'admin/view_farmer.html'

    def get_context_data(self, **kwargs):
        context = super(view_farmer, self).get_context_data(**kwargs)
        
        f = Farmer_Reg.objects.filter(status="approved")
        
        context['f'] = f
        return context


class Delete_farmer(TemplateView):
    def dispatch(self, request, *args, **kwargs):
        try:
            id = request.GET['id']
            farmer = Farmer_Reg.objects.get(id=id)
            farmer.delete()
            message = "Farmer Removed"
        except Farmer_Reg.DoesNotExist:
            message = "Farmer Not Found"
        
        return render(request, 'admin/view_farmer.html', {'message': message})

class auction_view(TemplateView):
    template_name = 'admin/approve_auction.html'

    def get_context_data(self, **kwargs):

        context = super(auction_view,self).get_context_data(**kwargs)
        # id=self.request.GET['id']
        # view_fe = Farmer_Reg.objects.get(id=id)
        feed = Auction.objects.all().order_by(
    # Show 'added' (new requests) first, then 'approved', then 'rejected' at the bottom
            models.Case(
                models.When(admin_status="added", then=1),
                models.When(admin_status="approved", then=2),
                models.When(admin_status="rejected", then=3),
                default=4,  # If there are other statuses
                output_field=models.IntegerField(),
            ),
            "-id",  # Sort by latest first within each group
        )
        # feed = Auction.objects.all().order_by("-admin_status", "-id")

        context['feed'] = feed
        return context

class auction_approve(View):
    def dispatch(self, request, *args, **kwargs):
        id = request.GET['id']
        act = Auction.objects.get(id=id)
        act.admin_status = 'approved'
        act.save()
        return render(request, 'admin/admin_index.html', {'message': " Auction Approved"})
    
class auction_reject(View):
    def dispatch(self, request, *args, **kwargs):
        # id = request.GET['id']
        # b = Auction.objects.get(pk=id)
        # b.status='Rejected'
        # b.save()
        # return render(request,'admin/admin_index.html',{'message':" Removed"})
        id = request.GET.get('id')  # Get auction ID from URL
        auction = get_object_or_404(Auction, pk=id)  # Get auction entry safely
        auction.admin_status = 'rejected'  # Update status
        auction.save()  # Save changes

        messages.error(request, "Auction Rejected")  # Add message

        return redirect('/admin/auction_approve')  # Redirect to auction approval page
    
class booking(TemplateView):
    template_name ='admin/booking.html'

    def get_context_data(self, **kwargs):

        context = super(booking,self).get_context_data(**kwargs)

        feed=fixed_auction.objects.filter(payment="paid")
        context['feed'] = feed
        return context



class view_product(TemplateView):
    template_name = 'admin/view_product.html'
    def get_context_data(self, **kwargs):
        context = super(view_product,self).get_context_data(**kwargs)
        view_pr = Product.objects.all()
        context['view_pr'] = view_pr
        return context

def toggle_block(request):
    farmer_id = request.GET.get('id')
    farmer = get_object_or_404(Farmer_Reg, user_id=farmer_id)
    if farmer.status == "approved":  # ✅ Only toggle approved farmers
        farmer.blocked = not farmer.blocked
        farmer.save()

        # if farmer.blocked:
        #     messages.warning(request, f"{farmer.user.first_name}'s account has been blocked.")
        # else:
        #     messages.success(request, f"{farmer.user.first_name}'s account has been unblocked.")

    return redirect('view_farmer')

def change_admin_password(request):
    if not request.user.is_superuser:  # ✅ Ensure only superuser can access
        messages.error(request, "Unauthorized access!")
        return redirect('/admin')

    if request.method == "POST":
        current_password = request.POST["current_password"]
        new_password = request.POST["new_password"]
        confirm_password = request.POST["confirm_password"]

        if not request.user.check_password(current_password):
            messages.error(request, "❌ Incorrect current password!")
            return redirect('change_admin_password')

        if new_password != confirm_password:
            messages.error(request, "❌ New passwords do not match!")
            return redirect('change_admin_password')

        request.user.set_password(new_password)
        request.user.save()
        update_session_auth_hash(request, request.user)  # ✅ Keep admin logged in after password change

        messages.success(request, "✅ Password updated successfully!")
        return redirect('/admin')

    return render(request, 'admin/change_password.html')

class EditProfileView(View):
    def get(self, request):
        user = request.user

        # Get user type
        try:
            user_type = user.usertype.type
        except:
            user_type = "Customer"  # Default user type

        # Fetch profile data based on type
        if user_type == "Farmer":
            profile_data = Farmer_Reg.objects.get(user=user)
        else:
            profile_data = Customer_Reg.objects.get(user=user)

        return render(request, 'admin/edit_profile.html', {"user": user, "profile_data": profile_data, "user_type": user_type})

    def post(self, request):
        user = request.user
        user.first_name = request.POST.get("first_name")
        user.email = request.POST.get("email")
        user.save()

        if user.usertype.type == "Farmer":
            profile = Farmer_Reg.objects.get(user=user)
        else:
            profile = Customer_Reg.objects.get(user=user)

        profile.phonenumber = request.POST.get("phone")
        profile.address = request.POST.get("address")
        profile.save()

        return redirect("profile")  # Redirect to profile page after saving

class ChangePasswordView(View):
    def get(self, request):
        return render(request, 'admin/change_password.html')

    def post(self, request):
        user = request.user
        old_password = request.POST.get("old_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        if not user.check_password(old_password):
            messages.error(request, "Old password is incorrect.")
            return redirect("change_password")

        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return redirect("change_password")

        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)  # Prevent logout after password change
        messages.success(request, "Password changed successfully.")
        return redirect("profile")