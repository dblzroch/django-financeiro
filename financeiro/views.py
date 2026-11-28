"""Financeiro views."""

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Conta, LancamentoCaixa


@login_required
def dashboard(request):
    """Financeiro dashboard with payable/receivable summary and cash flow."""
    contas = Conta.objects.filter(usuario=request.user)
    pendentes = contas.filter(status=Conta.Status.PENDENTE)
    pagas = contas.filter(status=Conta.Status.PAGO)
    vencidas = contas.filter(status=Conta.Status.VENCIDO)

    total_a_pagar = (
        contas.filter(tipo=Conta.Tipo.PAGAR, status=Conta.Status.PENDENTE).aggregate(
            total=Sum("valor")
        )["total"]
        or 0
    )
    total_a_receber = (
        contas.filter(tipo=Conta.Tipo.RECEBER, status=Conta.Status.PENDENTE).aggregate(
            total=Sum("valor")
        )["total"]
        or 0
    )

    lancamentos = LancamentoCaixa.objects.filter(usuario=request.user)[:20]

    return render(
        request,
        "financeiro/dashboard.html",
        {
            "contas": contas[:10],
            "pendentes": pendentes.count(),
            "pagas": pagas.count(),
            "vencidas": vencidas.count(),
            "total_a_pagar": total_a_pagar,
            "total_a_receber": total_a_receber,
            "lancamentos": lancamentos,
        },
    )


@login_required
def contas_list(request):
    """List all accounts for the current user."""
    contas = Conta.objects.filter(usuario=request.user)
    return render(request, "financeiro/contas_list.html", {"contas": contas})


@login_required
def conta_nova(request):
    """Create a new account."""
    if request.method == "POST":
        conta = Conta(
            usuario=request.user,
            descricao=request.POST.get("descricao", ""),
            valor=request.POST.get("valor") or 0,
            tipo=request.POST.get("tipo", Conta.Tipo.PAGAR),
            status=request.POST.get("status", Conta.Status.PENDENTE),
            vencimento=request.POST.get("vencimento") or None,
            pagamento=request.POST.get("pagamento") or None,
            categoria=request.POST.get("categoria", ""),
        )
        conta.full_clean()
        conta.save()
        return redirect("contas_list")
    return render(request, "financeiro/conta_form.html", {"conta": None})


@login_required
def conta_pagar(request, pk):
    """Mark an account as paid."""
    conta = get_object_or_404(Conta, pk=pk, usuario=request.user)
    conta.status = Conta.Status.PAGO
    conta.pagamento = timezone.now().date()
    conta.save()
    return redirect("contas_list")


@login_required
def fluxo_caixa(request):
    """Cash flow statement."""
    lancamentos = LancamentoCaixa.objects.filter(usuario=request.user)
    entradas = (
        lancamentos.filter(tipo=LancamentoCaixa.Tipo.ENTRADA).aggregate(total=Sum("valor"))["total"]
        or 0
    )
    saidas = (
        lancamentos.filter(tipo=LancamentoCaixa.Tipo.SAIDA).aggregate(total=Sum("valor"))["total"]
        or 0
    )
    return render(
        request,
        "financeiro/fluxo_caixa.html",
        {
            "lancamentos": lancamentos,
            "entradas": entradas,
            "saidas": saidas,
            "saldo": entradas - saidas,
        },
    )


@login_required
def lancamento_novo(request):
    """Create a new cash flow entry."""
    if request.method == "POST":
        lancamento = LancamentoCaixa(
            usuario=request.user,
            descricao=request.POST.get("descricao", ""),
            valor=request.POST.get("valor") or 0,
            tipo=request.POST.get("tipo", LancamentoCaixa.Tipo.ENTRADA),
            data=request.POST.get("data") or timezone.now().date(),
        )
        lancamento.full_clean()
        lancamento.save()
        return redirect("fluxo_caixa")
    return render(request, "financeiro/lancamento_form.html", {"lancamento": None})
