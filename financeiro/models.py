"""Financeiro models."""

from django.contrib.auth.models import User
from django.db import models


class Conta(models.Model):
    """Conta a pagar ou a receber."""

    class Tipo(models.TextChoices):
        PAGAR = "pagar", "Pagar"
        RECEBER = "receber", "Receber"

    class Status(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        PAGO = "pago", "Pago"
        VENCIDO = "vencido", "Vencido"

    descricao = models.CharField(max_length=200)
    valor = models.DecimalField(max_digits=12, decimal_places=2)
    tipo = models.CharField(max_length=10, choices=Tipo.choices, default=Tipo.PAGAR)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDENTE)
    vencimento = models.DateField()
    pagamento = models.DateField(null=True, blank=True)
    categoria = models.CharField(max_length=100, blank=True)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-vencimento"]

    def __str__(self) -> str:
        return f"{self.descricao} - R$ {self.valor}"


class LancamentoCaixa(models.Model):
    """Movimento de fluxo de caixa."""

    class Tipo(models.TextChoices):
        ENTRADA = "entrada", "Entrada"
        SAIDA = "saida", "Saida"

    descricao = models.CharField(max_length=200)
    valor = models.DecimalField(max_digits=12, decimal_places=2)
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    data = models.DateField()
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data", "-criado_em"]

    def __str__(self) -> str:
        return f"{self.descricao} - R$ {self.valor}"
