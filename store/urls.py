from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('product/<int:product_id>/', views.product_detail,name='product_detail'),
    path('product/<int:product_id>/review/',views.add_review,name='add_review',),
    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('cart/', views.cart_detail, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    path("checkout/", views.checkout, name="checkout"),
    path("demo-payment/<int:order_id>/", views.demo_payment, name="demo_payment"),
    path("order-success/<int:order_id>/", views.order_success, name="order_success"),
    path("my-orders/", views.my_orders, name="my_orders"),
    path("my-orders/<int:order_id>/",views.order_detail,name="order_detail",),
    path("my-orders/<int:order_id>/cancel/",views.cancel_order,name="cancel_order",),


]