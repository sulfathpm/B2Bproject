from django.contrib.auth.models import User
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect, render
from django.views.generic import TemplateView,View
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.core.files.storage import default_storage

from B2B_App.models import Auction 
from B2B_App.models import Product, Farmer_Reg, Auction, fixed_auction, chat
from django.db.models import Case, When, Value, IntegerField


class Indexview(TemplateView):
    template_name = 'farmer/farmer_index.html'
    


class Add_Product(TemplateView):
    template_name = 'farmer/add_product.html'



    def post(self, request,*args,**kwargs):



        farmer = Farmer_Reg.objects.get(user_id=self.request.user.id)
        name = request.POST['name']

        price = request.POST['price']
        quantity=request.POST['qty']
        desc = request.POST['desc']
        a_date = request.POST['a_date']
        d_date = request.POST['d_date']
        category = request.POST.get('category')
        image = request.FILES['image']
        fii = FileSystemStorage()
        filesss = fii.save(image.name, image)

        se = Product()
        se.farmer = farmer
        se.name = name
        se.auction_date=a_date
        se.delivery_date=d_date
        se.category=category
        se.quantity=quantity
        se.image=filesss
        se.price = price
        se.desc = desc

        se.save()

        return render(request, 'farmer/farmer_index.html', {'message': "Product Added"})


class Auction_Amount(TemplateView):
    template_name = 'farmer/view_auction_amount.html'

    def get_context_data(self, **kwargs):

        # context = super(Auction_Amount,self).get_context_data(**kwargs)

        # view_fe = Farmer_Reg.objects.get(user_id=self.request.user.id)
        # # feed=Auction.objects.filter(farmer_id=view_fe.id, admin_status="approved", status="added")
        # # ✅ Fetch all auctions, including rejected ones
        # feed = Auction.objects.filter(farmer_id=view_fe.id).exclude(status="confirm")

        context = super(Auction_Amount, self).get_context_data(**kwargs)

        view_fe = Farmer_Reg.objects.get(user_id=self.request.user.id)

        # ✅ Fetch all auctions except confirmed ones & sort them
        feed = Auction.objects.filter(farmer_id=view_fe.id).exclude(status="confirm").order_by(
            Case(
                When(status="Rejected", then=Value(1)),  # Move Rejected to the Bottom
                default=Value(0),  # Keep other statuses at the top
                output_field=IntegerField(),
            ),
            "-id"  # Show newest bids first
        )

        context['feed'] = feed
        return context

    def post(self, request, *args, **kwargs):
        search =request.POST['search']
        feed = Auction.objects.filter(product_name__icontains=search,status='added').order_by('price')
        return render(request, 'farmer/search.html', {'feed': feed})

class Auction_submit(TemplateView):
    template_name = 'farmer/view_auction_amount.html'

    def post(self, request, *args, **kwargs):
        id = request.POST['id']  # Auction ID
        id2 = request.POST['id2']  # Product ID

        name = request.POST['name']
        cus_price = request.POST['cus_price']
        price = request.POST['price']
        d_date = request.POST['d_date']
        cu_name = request.POST['cu_name']
        f_name = request.POST['f_name']

        action = request.POST['action']

        if Auction.objects.filter(product_id=id2, status='confirm').exists():
            return render(request, 'farmer/farmer_index.html', {'message': "Already Added"})
        else:
            # Update Auction Status
            act = Auction.objects.get(id=id)
            act.message = action
            act.status = 'confirm'
            act.save()

            # Create Fixed Auction Entry
            a = fixed_auction()
            a.price = price
            a.product_name = name
            a.date = d_date
            a.message = action
            a.customer_id = cu_name
            a.farmer_id = f_name
            a.Auction_price = cus_price
            a.status = 'Approved'
            a.payment = 'added'
            a.save()

            # ✅ Update Product Status to 'sold'
            product = Product.objects.get(id=id2)
            product.status = 'sold'
            product.save()

            return render(request, 'farmer/farmer_index.html', {'message': "Price Confirmed & Product Sold"})
        
class auction_reject(View):
    def dispatch(self, request, *args, **kwargs):
        auction_id = request.GET.get('id')  # ✅ Get auction ID from request

        # ✅ Fix: Use get_object_or_404 to fetch the auction entry
        auction_entry = get_object_or_404(Auction, id=auction_id)

        # ✅ Fix: Update the status using the correct variable name
        auction_entry.status = 'Rejected'
        auction_entry.save()

        return redirect('/farmer/Auction_Amount')  # ✅ Redirect back to auction list
        # id = request.GET.get('id')

        # # ✅ Fix: Use get_object_or_404 to fetch the auction entry
        # auction_entry = get_object_or_404(Auction, id=id)

        # # ✅ Fix: Update the status instead of trying to delete or use an undefined variable
        # auction_entry.status = 'Rejected'
        # auction_entry.save()
        # messages.success(request, "Auction request has been rejected.")

        # return redirect('/farmer/view_auction_amount')
        
class view_product(TemplateView):
    template_name = 'farmer/view_product.html'


    def get_context_data(self, **kwargs):

        context = super(view_product,self).get_context_data(**kwargs)
        f = Farmer_Reg.objects.get(user_id=self.request.user.id)
        view_pr = Product.objects.filter(farmer_id=f.id)
        context['view_pr'] = view_pr
        return context

# class Delete_product(TemplateView):
#     def dispatch(self,request,*args,**kwargs):
#         id = request.GET['id']
#         Product.objects.get(id=id).delete()

#         return render(request,'farmer/View_product.html',{'message':"Product Removed"})
class Hide_product(View):
    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        product.is_hidden = not product.is_hidden  # Toggle visibility
        product.save()
        return redirect('/farmer/view_product')  # Redirect properly


class Fixed_Action(TemplateView):
    template_name = 'farmer/fixed_action.html'


    def get_context_data(self, **kwargs):

        context = super(Fixed_Action,self).get_context_data(**kwargs)
        f = Farmer_Reg.objects.get(user_id=self.request.user.id)
        view_pr = fixed_auction.objects.filter(farmer_id=f.id)

        context['view_pr'] = view_pr
        return context


class view_message(TemplateView):
    template_name = 'farmer/view_message.html'


    def get_context_data(self, **kwargs):

        context = super(view_message,self).get_context_data(**kwargs)
        f = Farmer_Reg.objects.get(user_id=self.request.user.id)
        view_pr = chat.objects.filter(farmer_id=f.id)

        context['view_pr'] = view_pr
        return context

    def post(self, request, *args, **kwargs):
        # complaint = actions.objects.get(user_id=self.request.id)
        id = request.POST['id']
        action = request.POST['reply']
        act = chat.objects.get(id=id)
        # act.complaint=complaint
        act.reply = action

        act.status = 'replied'
        act.save()

        return render(request, 'farmer/farmer_index.html', {'message': "Replied"})

class SendReply(View):
    def post(self, request, *args, **kwargs):
        message_id = request.POST.get('id')  # ✅ Get the message ID
        reply_text = request.POST.get('reply')  # ✅ Get the reply text

        message = chat.objects.get(id=message_id)  
        message.reply = reply_text  # ✅ Update the reply field
        message.status = 'replied'  # ✅ Mark as replied
        message.save()

        messages.success(request, "Reply sent successfully.")  
        return redirect('/farmer/view_message')  # ✅ Redirect back
    
    
class booking(TemplateView):
    template_name ='farmer/booking.html'

    def get_context_data(self, **kwargs):

        context = super(booking,self).get_context_data(**kwargs)

        cus = Farmer_Reg.objects.get(user_id=self.request.user.id)
        feed=fixed_auction.objects.filter(farmer_id=cus.id, payment="paid").select_related('customer')
        context['feed'] = feed
        return context

class Fixed_Auction_Details(TemplateView):
    template_name = 'farmer/fixed_auction_details.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        auction_id = self.kwargs['id']
        context['auction'] = get_object_or_404(fixed_auction, id=auction_id)
        return context

class UpdateTracking(View):
    def post(self, request, id):
        order = get_object_or_404(fixed_auction, id=id)
        new_status = request.POST.get("delivery_status")

        # ✅ Update the delivery status
        order.delivery_status = new_status
        order.save()

        messages.success(request, "Order status updated successfully.")
        return redirect('/farmer/booking')  # ✅ Redirect back

def update_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        product.name = request.POST['name']
        product.quantity = request.POST['quantity']
        product.price = request.POST['price']
        product.auction_date = request.POST['auction_date']
        product.delivery_date = request.POST['delivery_date']
        product.status = request.POST['status']

        # Handle Image Upload
        if 'image' in request.FILES:
            if product.image:  # Delete old image if exists
                default_storage.delete(product.image.path)
            product.image = request.FILES['image']

        product.save()
        return redirect('farmer:view_product')

    return render(request, 'farmer/update_product.html', {'product': product})