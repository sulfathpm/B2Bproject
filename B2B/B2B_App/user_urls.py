from django.urls import path
from B2B_App.user_views import Add_Action, Product_details
from B2B_App.user_views import TrackOrder
# from B2B_App.user_views import product_list
from B2B_App.views import ProfileView

from B2B_App.user_views import Indexview, Product_details, Add_Action, Status_Auc, Send_message, message_reply, Auction_view, Payment,\
    Make_Payment,booking

app_name = 'user'


urlpatterns = [

    path('',Indexview.as_view(),name='index'),
    path('Auction_Status',Status_Auc.as_view()),
    # path('Send_message',Send_message.as_view()),
    path('Send_message/', Send_message.as_view(), name='send_message'),
    path('message_reply',message_reply.as_view()),
    path('Auction_view',Auction_view.as_view()),
    path('Payment',Payment.as_view()),
    path('Make_Payment',Make_Payment.as_view()),
    path('booking',booking.as_view()),
    path('Product_details/', Product_details.as_view(), name='product_details'),
    path('Add_Action/', Add_Action.as_view(), name='add_action'),
    path('track_order/', TrackOrder.as_view(), name='track_order'),
    # path('products/', product_list, name='product_list'),
    path('profile', ProfileView.as_view(), name='profile'),


]
def urls():
    return urlpatterns, 'user','user'