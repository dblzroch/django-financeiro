"""Tests for django-financeiro."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from financeiro.models import Conta, LancamentoCaixa


class ContaModelTests(TestCase):
    def test_conta_str(self) -> None:
        usuario = User.objects.create_user(username="user1", password="pass")
        conta = Conta.objects.create(
            usuario=usuario,
            descricao="Luz",
            valor=120.50,
            tipo=Conta.Tipo.PAGAR,
            status=Conta.Status.PENDENTE,
            vencimento="2026-12-10",
        )
        self.assertIn("Luz", str(conta))


class LancamentoCaixaModelTests(TestCase):
    def test_lancamento_str(self) -> None:
        usuario = User.objects.create_user(username="user2", password="pass")
        lancamento = LancamentoCaixa.objects.create(
            usuario=usuario,
            descricao="Venda",
            valor=500.00,
            tipo=LancamentoCaixa.Tipo.ENTRADA,
            data="2026-12-01",
        )
        self.assertIn("Venda", str(lancamento))


class ContaViewTests(TestCase):
    def setUp(self) -> None:
        self.usuario = User.objects.create_user(username="finuser", password="pass")
        self.client.login(username="finuser", password="pass")

    def test_dashboard_requires_login(self) -> None:
        self.client.logout()
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_shows_summary(self) -> None:
        Conta.objects.create(
            usuario=self.usuario,
            descricao="Internet",
            valor=100.00,
            tipo=Conta.Tipo.PAGAR,
            status=Conta.Status.PENDENTE,
            vencimento="2026-12-10",
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Internet")

    def test_conta_nova_creates_conta(self) -> None:
        response = self.client.post(
            reverse("conta_nova"),
            {
                "descricao": "Água",
                "valor": "80.00",
                "tipo": Conta.Tipo.PAGAR,
                "status": Conta.Status.PENDENTE,
                "vencimento": "2026-12-15",
                "categoria": "Utilidade",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Conta.objects.filter(usuario=self.usuario, descricao="Água").exists())

    def test_conta_pagar_marks_as_paid(self) -> None:
        conta = Conta.objects.create(
            usuario=self.usuario,
            descricao="Telefone",
            valor=60.00,
            tipo=Conta.Tipo.PAGAR,
            status=Conta.Status.PENDENTE,
            vencimento="2026-12-05",
        )
        response = self.client.post(reverse("conta_pagar", args=[conta.pk]))
        self.assertEqual(response.status_code, 302)
        conta.refresh_from_db()
        self.assertEqual(conta.status, Conta.Status.PAGO)


class FluxoCaixaViewTests(TestCase):
    def setUp(self) -> None:
        self.usuario = User.objects.create_user(username="caixauser", password="pass")
        self.client.login(username="caixauser", password="pass")

    def test_fluxo_caixa_shows_lancamentos(self) -> None:
        LancamentoCaixa.objects.create(
            usuario=self.usuario,
            descricao="Recebimento",
            valor=1000.00,
            tipo=LancamentoCaixa.Tipo.ENTRADA,
            data="2026-12-01",
        )
        response = self.client.get(reverse("fluxo_caixa"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Recebimento")

    def test_lancamento_novo_creates_lancamento(self) -> None:
        response = self.client.post(
            reverse("lancamento_novo"),
            {
                "descricao": "Compra material",
                "valor": "200.00",
                "tipo": LancamentoCaixa.Tipo.SAIDA,
                "data": "2026-12-02",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            LancamentoCaixa.objects.filter(
                usuario=self.usuario, descricao="Compra material"
            ).exists()
        )
