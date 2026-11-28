"""Financeiro URL Configuration"""

from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("contas/", views.contas_list, name="contas_list"),
    path("contas/nova/", views.conta_nova, name="conta_nova"),
    path("contas/<int:pk>/pagar/", views.conta_pagar, name="conta_pagar"),
    path("fluxo-caixa/", views.fluxo_caixa, name="fluxo_caixa"),
    path("fluxo-caixa/novo/", views.lancamento_novo, name="lancamento_novo"),
]
