"""Financeiro admin."""

from django.contrib import admin

from .models import Conta, LancamentoCaixa

admin.site.register(Conta)
admin.site.register(LancamentoCaixa)
