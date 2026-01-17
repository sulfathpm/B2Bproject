from django.urls import path
from B2B_App.views import ProfileView


from B2B_App.admin_views import Indexview, Farmer_varify, ApproveView, RejectView,Generate_complaints ,view_farmer ,Delete_farmer, auction_view, auction_approve, view_product, auction_reject,\
    booking,toggle_block,change_admin_password,EditProfileView,ChangePasswordView

# app_name = 'admin'

urlpatterns = [

    path('',Indexview.as_view()),
    path('Farmer_varify', Farmer_varify.as_view(), name='Farmer_varify'),
    path('approve', ApproveView.as_view(), name='approve'),  
    path('reject', RejectView.as_view(), name='reject'),
    path('Generate_complaints',Generate_complaints.as_view()),
    path('view_farmer',view_farmer.as_view(),name='view_farmer'),
    path('Delete_farmer',Delete_farmer.as_view()),
    path('view_product', view_product.as_view()),
    path('auction_approve',auction_view.as_view()),
    path('auc_approve',auction_approve.as_view()),
    path('auction_reject',auction_reject.as_view()),
    path('booking',booking.as_view()),
    path('toggle_block/', toggle_block, name='toggle_block'),
    path('change_password/', change_admin_password, name='change_admin_password'),
    path('admin/profile', ProfileView.as_view(), name='admin_profile'),
    path('profile/edit', EditProfileView.as_view(), name='edit_profile'),
    path('profile/change-password', ChangePasswordView.as_view(), name='change_password'),  
]
def urls():
    return urlpatterns, 'admin','admin'