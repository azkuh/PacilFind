from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.index, name="index"),
    path("barang/<int:pk>/", views.item_detail, name="item_detail"),
    path("lapor/temukan/", views.report_found, name="report_found"),
    path("lapor/hilang/", views.report_lost, name="report_lost"),
]
