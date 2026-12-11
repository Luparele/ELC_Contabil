import datetime
import io
import zipfile
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from APP.forms import CategoriaForm
from APP.models import Categoria, Despesa, Fornecedor, Receita


class AtalhosDashboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='tester', password='secret')
        self.client.force_login(self.user)
        self.fornecedor = Fornecedor.objects.create(usuario=self.user, nome='Cliente Exemplo')
        self.cat_receita = Categoria.objects.create(
            usuario=self.user,
            nome='Mensalidade',
            tipo='R',
            lembrete_dashboard=True,
        )
        self.cat_despesa = Categoria.objects.create(
            usuario=self.user,
            nome='Internet',
            tipo='D',
            lembrete_dashboard=True,
        )
        self.cat_sem_lembrete = Categoria.objects.create(
            usuario=self.user,
            nome='Outros',
            tipo='D',
            lembrete_dashboard=False,
        )

    def test_categoria_form_sim_nao(self):
        form = CategoriaForm(
            data={'nome': 'Aluguel', 'tipo': 'D', 'lembrete_dashboard': 'True'}
        )
        self.assertTrue(form.is_valid())
        cat = form.save()
        self.assertTrue(cat.lembrete_dashboard)

        form_nao = CategoriaForm(
            data={'nome': 'Material', 'tipo': 'D', 'lembrete_dashboard': 'False'}
        )
        self.assertTrue(form_nao.is_valid())
        cat_nao = form_nao.save()
        self.assertFalse(cat_nao.lembrete_dashboard)

    def test_cards_aparecem_somente_quando_pendentes_no_mes_corrente(self):
        # Lançamento no mês anterior não deve suprimir o card do mês corrente
        hoje = datetime.date.today()
        primeiro_dia_mes = hoje.replace(day=1)
        mes_anterior = primeiro_dia_mes - datetime.timedelta(days=1)
        Despesa.objects.create(
            usuario=self.user,
            descricao='Internet',
            valor=Decimal('100.00'),
            data=mes_anterior,
            categoria=self.cat_despesa,
        )

        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        pendentes = resp.context['atalhos_pendentes']
        self.assertIn(self.cat_receita, pendentes)
        self.assertIn(self.cat_despesa, pendentes)
        self.assertNotIn(self.cat_sem_lembrete, pendentes)

    def test_lancamento_rapido_salva_e_oculta_card_no_mes(self):
        resp = self.client.post(
            reverse('lancamento_rapido'),
            {
                'tipo': 'R',
                'descricao': 'Mensalidade',
                'valor': '1500.50',
                'categoria': self.cat_receita.id,
                'fornecedor': self.fornecedor.id,
            },
        )
        self.assertRedirects(resp, reverse('dashboard'))

        receita = Receita.objects.get(usuario=self.user, categoria=self.cat_receita)
        self.assertEqual(receita.descricao, 'Mensalidade')
        self.assertEqual(receita.valor, Decimal('1500.50'))
        self.assertEqual(receita.data, datetime.date.today())
        self.assertEqual(receita.fornecedor, self.fornecedor)

        resp_dash = self.client.get(reverse('dashboard'))
        pendentes = resp_dash.context['atalhos_pendentes']
        self.assertNotIn(self.cat_receita, pendentes)
        self.assertIn(self.cat_despesa, pendentes)

    def test_termometro_teto_mei_por_ano(self):
        Receita.objects.create(
            usuario=self.user,
            descricao='Servico',
            valor=Decimal('40500.00'),
            data=datetime.date.today(),
            categoria=self.cat_receita,
        )
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        ano = datetime.date.today().year
        esperado = Decimal('140000.00') if ano >= 2028 else (Decimal('110000.00') if ano == 2027 else Decimal('81000.00'))
        self.assertEqual(resp.context['teto_mei'], esperado)
        self.assertEqual(resp.context['restante_teto_mei'], esperado - Decimal('40500.00'))
        self.assertFalse(resp.context['excedeu_teto_mei'])

    def test_alerta_esquecidos_mes_anterior(self):
        hoje = datetime.date.today()
        mes_anterior = hoje.replace(day=1) - datetime.timedelta(days=1)

        # Sem lançamentos no mês anterior -> ambas categorias com lembrete aparecem
        resp = self.client.get(reverse('dashboard'))
        esquecidos = resp.context['esquecidos_mes_anterior']
        self.assertIn(self.cat_receita, esquecidos)
        self.assertIn(self.cat_despesa, esquecidos)
        self.assertNotIn(self.cat_sem_lembrete, esquecidos)

        # Lançando ambas no mês anterior -> lista fica vazia
        Receita.objects.create(
            usuario=self.user,
            descricao='Mensalidade',
            valor=Decimal('1000.00'),
            data=mes_anterior,
            categoria=self.cat_receita,
        )
        Despesa.objects.create(
            usuario=self.user,
            descricao='Internet',
            valor=Decimal('100.00'),
            data=mes_anterior,
            categoria=self.cat_despesa,
        )
        resp2 = self.client.get(reverse('dashboard'))
        self.assertEqual(resp2.context['esquecidos_mes_anterior'], [])

    def test_backup_zip_apenas_superuser(self):
        # Usuário comum recebe 403
        resp_user = self.client.get(reverse('baixar_backup_zip'))
        self.assertEqual(resp_user.status_code, 403)

        # Superusuário recebe .zip válido sem venv
        admin = User.objects.create_superuser(username='admin', email='a@a.com', password='secret')
        self.client.force_login(admin)
        resp_admin = self.client.get(reverse('baixar_backup_zip'))
        self.assertEqual(resp_admin.status_code, 200)
        expected_date = datetime.date.today().strftime('%d-%m-%Y')
        self.assertIn(f'attachment; filename="backup_ELC_Contabil_{expected_date}_', resp_admin['Content-Disposition'])
        content = b''.join(resp_admin.streaming_content)
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            names = zf.namelist()
            self.assertTrue(any(name.endswith('manage.py') for name in names))
            self.assertFalse(any('/venv/' in name or '\\venv\\' in name for name in names))
