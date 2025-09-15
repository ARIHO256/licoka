from django.urls import path, include
from .import views
from django.contrib.admin.views.decorators import staff_member_required

urlpatterns = [

    path('', views.index, name='index'),
    path('landing', views.landing, name='landing'),
    path('contacts', views.contacts, name='contacts'),
    path('life', views.life, name='life'),
    path('fees', views.fees, name='fees'),
    path('academics/', views.site_academics, name='academics'),
    path('about/', views.about, name='about'),
    path('site_services/', views.site_services, name='site_services'),
    path('news/', views.news, name='news'),


















    
    # path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    # path('add_product/', views.add_product, name='add_product'),
    # path('add_success/', views.success_add, name='add_success'),
    # path('products/', views.products, name='dashboard-products'),
    # path('product_list/', views.product_list, name='product_list'),
    # path('user_product_list/', views.user_product_list, name='user_product_list'),
    # path('product_delete/<int:pk>/', views.product_delete, name='product_delete'),
    # path('product_update/<int:pk>/', views.product_update, name='product_update'),
    # path('product_edit/', views.product_edit, name='product_edit'),
    # path('sell_list/', views.sell_list, name='sell_list'),
    # path('product/add-to-cart/<str:product>/<str:price>/', views.add_to_cart, name='add_to_cart'),
    # path('product/cart/', views.cart_view, name='cart_view'),
    # path('view_orders/', views.view_orders, name='view_orders'),
    # path('remove_from_cart/<str:product>/', views.remove_from_cart, name='remove_from_cart'),
    # path('receipt_detail/', views.receipt_detail, name='receipt_detail'),
    # path('create_receipt/', views.create_receipt, name='create_receipt'),
    # #path('product-autocomplete/', views.ProductAutocomplete.as_view(), name='product-autocomplete'),
    # path('receipt_detail/<int:receipt_id>/', views.receipt_detail, name='receipt_detail'),
    # path('receipt_info/', views.receipt_info, name='receipt_info'),
    # path('sales/', views.sales, name='sales'),
    # path('dash/', views.pro, name='dash'),
    # path('success_sales/', views.success_sales, name='success_sales'),
    # path('report/', views.report, name='report'),
    # path('nbf/', views.nbf, name='nbf'),
    # path('my_requisitions/', views.my_requisitions, name='my_requisition'),
    # path('requisitions/', views.requisitions, name='requisitions'),
    # path('approve/<int:receipt_id>/<int:item_id>/', views.approve, name='approve'),
    # path('dep_approved_requisitions/', views.dep_approved_requisitions, name='dep_approved_requisitions'),
    # path('dos_requisitions/', views.dos_requisitions, name='dos_requisitions'),
    # path('dos_approved_requisitions/', views.dos_approved_requisitions, name='dos_approved_requisitions'),
    # path('spt_approved_requisitions/', views.spt_approved_requisitions, name='spt_approved_requisitions'),
    #  path('spt_declined_requisitions/', views.spt_declined_requisitions, name='spt_declined_requisitions'),
    # path('hm_requisitions/', views.hm_requisitions, name='hm_requisitions'),
    # path('happrove/<int:receipt_id>/<int:item_id>/', views.happrove, name='happrove'),
    # path('dapprove/<int:receipt_id>/<int:item_id>/', views.dapprove, name='dapprove'),
    # path('suapprove/<int:receipt_id>/<int:item_id>/', views.suapprove, name='suapprove'),
    # path('hm_approved/', views.hm_approved_requisitions, name='hm_approved'),
    # path('store_requisitions/', views.store_requisitions, name='store_requisitions'),
    # path('sapprove/<int:receipt_id>/<int:item_id>/', views.sapprove, name='sapprove'),
    # path('store_approved_requisitions/', views.store_approved_requisitions, name='store approved_requisitions'),
    # path('create_requisition/', views.create_requisition, name='create_requisition'),
    # path('processed_requisitions/', views.processed_requisitions, name='processed_requisitions'),  
    # path('finance_requisitions/', views.finance_requisitions, name='finance_requisitions'),  
    # # path('fapprove/<int:receipt_id>/<int:item_id>/', views.fapprove, name='fapprove'),
    # # path('fin_approved_requisitions/', views.fin_approved_requisitions, name='fin approved_requisitions'),
    # path('receipts_list/', views.receipt_list, name='receipt_list'),
    # path('message/', views.message, name='message'),
    # path('dos_decline/<int:receipt_id>/<int:item_id>/', views.dos_cline, name='dos_decline'),
    # path('spt_decline/<int:receipt_id>/<int:item_id>/', views.spt_cline, name='spt_decline'),
    # path('dep_decline/<int:receipt_id>/<int:item_id>/', views.dep_cline, name='dep_decline'),
    # path('hm_decline/<int:receipt_id>/<int:item_id>/', views.hm_cline, name='hm_decline'),
    # path('store_decline/<int:receipt_id>/<int:item_id>/', views.store_cline, name='store_decline'),
    # # path('fin_decline/<int:receipt_id>/<int:item_id>/', views.fin_cline, name='fin_decline'),
    # path('dos_declined_requisitions/', views.dos_declined_requisitions, name='dos_declined_requisitions'),
    # path('dep_declined_requisitions/', views.dep_declined_requisitions, name='dep_declined_requisitions'),
    # path('hm_declined_requisitions/', views.hm_declined_requisitions, name='hm_declined_requisitions'),
    # path('store_declined_requisitions/', views.store_declined_requisitions, name='store_declined_requisitions'),
    # # path('fin_declined_requisitions/', views.fin_declined_requisitions, name='fin_declined_requisitions'),
    # path('spt_requisitions/', views.spt_requisitions, name='spt_requisitions'),
    # path('process_item/', views.process_item, name='process_item'),
    # path('processed_items/', views.processed_items_list, name='processed_items_list'),
    # path('food-products/', views.food_products, name='food_products'),
    # path('process-food-products/', views.process_food_products, name='process_food_products'),
    # path('fapproved/', views.fapproved_items, name='fapproved'),
    # path('fdapproved/', views.fdapproved_items, name='fdapproved'),
    # path('approve_item/<int:item_id>/', views.approve_item, name='approve_item'),
    # path('decline_item/<int:item_id>/', views.decline_item, name='decline_item'),
    # path('store_food_requisitions/', views.store_food_requisitions, name='store_food_requisitions'),
    # path('approved_food_requisitions/', views.approved_food_requisitions, name='approved_food_requisitions'),
    # path('process_food/<int:receipt_item_id>/', views.process_food, name='process_food'),
    # path('processed_food_items/', views.processed_food_items_list, name='processed_food_items'),
    # path('food_item_report/', views.food_item_report, name='food_item_report'),
    # path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    # path('add-quantity/<int:product_id>/', views.add_quantity, name='add_quantity'),
    # # path('add-quantity/<int:product_id>/', views.add_quantity, name='add_quantity'),
    # path('item_list/', views.item_list, name='item_list'),
    # path('added_item/', views.added_item, name='added_item'),
    # path('store_manager_dashboard/', views.store_manager_dashboard, name='store_manager_dashboard'),
    # path('head_teacher_dashboard/', views.head_teacher_dashboard, name='head_teacher_dashboard'),
    # path('dos_dashboard/', views.dos_dashboard, name='dos_dashboard'),
    # path('teacher_dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    # path('spt_staff_dashboard/', views.spt_staff_dashboard, name='spt_staff_dashboard'),
    # path('finance_dashboard/', views.finance_dashboard, name='finance_dashboard'),
    # path('dep_head_dashboard/', views.dep_head_dashboard, name='dep_head_dashboard'),
    # path('director_dashboard/', views.director_dashboard, name='director_dashboard'),
    # path('get-product-units/', views.get_product_units, name='get_product_units'),
    # path('low_stock_products/', views.low_stock_products, name='low_stock_products'),
    # path('create_enotice/', views.create_enotice, name='create_enotice'),
    # path('enotice_list/', views.enotice_list, name='enotice_list'),
    ]