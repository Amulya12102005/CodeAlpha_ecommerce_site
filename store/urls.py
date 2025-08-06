from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('signup/', views.signup, name='signup'),
    path('my-orders/', views.order_history, name='order_history'),
    path('order-success/', views.order_success, name='order_success'), 
    path('order-receipt/<int:order_id>/', views.order_receipt, name='order_receipt'),
    path('profile/', views.profile_view, name='profile'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('orders/delete/<int:order_id>/', views.delete_order, name='delete_order'),
    path('delete-order/<int:order_id>/', views.delete_order, name='delete_order'),
    #path('place-order/', views.place_order, name='place_order'),

]



