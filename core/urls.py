from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.index, name="index"),
    path("barang/<int:pk>/", views.item_detail, name="item_detail"),
    path("barang/<int:pk>/klaim/<int:claim_id>/", views.claim_action, name="claim_action"),
    path("lapor/temukan/", views.report_found, name="report_found"),
    path("lapor/hilang/", views.report_lost, name="report_lost"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("laporan-saya/", views.my_reports, name="my_reports"),
    path("laporan-saya/<int:pk>/status/", views.toggle_report_status, name="toggle_report_status"),
    path("laporan-saya/<int:pk>/hapus/", views.delete_report, name="delete_report"),
]
