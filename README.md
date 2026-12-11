# 💼 ELC Contábil — Gestão Financeira para MEI

Sistema web desenvolvido em Django para controle financeiro de Microempreendedor Individual (MEI), com acompanhamento de receitas, despesas, fornecedores/clientes, contas bancárias, DASN-SIMEI e relatórios para declaração à Receita Federal.

---

## ✨ Principais Funcionalidades

### 🎯 Controle Financeiro e MEI
- ✅ **Lançamentos Rápidos no Dashboard:** cards expansíveis em acordeão para categorias recorrentes pendentes no mês corrente (configurável por categoria).
- ✅ **Alerta de Lançamentos Esquecidos:** aviso dispensável no topo do Dashboard quando categorias com lembrete ficaram sem lançamento no mês anterior.
- ✅ **Termômetro do Teto Anual do MEI:** acompanhamento automático do faturamento bruto anual em relação ao limite vigente (`2026: R$ 81.000,00`, `2027: R$ 110.000,00`, `2028+: R$ 140.000,00`).
- ✅ **Gestão de DASN-SIMEI:** registro das declarações anuais com valor bruto, data de envio e upload de comprovante PDF.
- ✅ **Receitas, Despesas e Fornecedores:** CRUD completo com anexos de comprovantes, filtros avançados e consulta de CNPJ.
- ✅ **Perfil da Empresa e Contas Bancárias:** dados cadastrais do MEI e múltiplas contas com conta preferencial.

### 📊 Relatórios e Exportações
- ✅ **Dashboard Interativo:** evolução dos últimos 6 meses, despesas anuais por categoria, evolução do balanço e comparativo mês atual vs. anterior (Chart.js).
- ✅ **Exportações:** relatórios em **PDF** (ReportLab), **Excel** (OpenPyXL) e **CSV** preservando os filtros aplicados.

### 🔌 API REST
- ✅ **Django REST Framework** com paginação, filtros, busca e ordenação.
- ✅ **Documentação Interativa:** Swagger UI (`/swagger/`) e ReDoc (`/redoc/`).
- ✅ **CORS** configurado para integrações externas (`django-cors-headers`).

### 🎨 Interface e Experiência
- ✅ **Modo Claro e Modo Noturno suave:** paleta de alto contraste adaptada inclusive para gráficos (Chart.js), modais, dropdowns e tabelas.
- ✅ **Responsivo + PWA:** layout adaptado para desktop e mobile (com botão flutuante de ação rápida no celular) e suporte a instalação como Progressive Web App.

---

## 🚀 Tecnologias

- **Backend:** Python 3.12+, Django 5.2
- **API REST:** Django REST Framework, `django-filter`, `drf-yasg`, `django-cors-headers`
- **Banco de Dados:** SQLite
- **Frontend:** Bootstrap 5.3, Bootstrap Icons, Chart.js
- **Relatórios:** ReportLab, OpenPyXL

---

## 📦 Instalação Local

```bash
# 1. Clone o repositório
git clone https://github.com/Luparele/ELC_Contabil.git
cd ELC_Contabil

# 2. Crie e ative o ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. Instale as dependências
pip install -r requirements.txt

# 4. (Opcional) Configure variáveis de ambiente
cp .env.example .env

# 5. Aplique as migrações e crie o superusuário
python manage.py migrate
python manage.py createsuperuser

# 6. Execute o servidor de desenvolvimento
python manage.py runserver
```

Acesse:
- **Sistema:** `http://localhost:8000/`
- **Swagger UI:** `http://localhost:8000/swagger/`
- **ReDoc:** `http://localhost:8000/redoc/`
- **API v1:** `http://localhost:8000/api/v1/`

---

## 🧪 Testes

```bash
python manage.py check
python manage.py test APP
```

---

## ☁️ Atualização em Produção (PythonAnywhere)

```bash
cd ~/ELC_Contabil
workon venv
git pull
python manage.py migrate
python manage.py collectstatic --noinput
```

Em seguida, clique em **Reload** na aba **Web** do painel do PythonAnywhere.

---

## 📁 Estrutura do Projeto

```text
ELC_Contabil/
├── APP/                        # Aplicação principal (models, views, forms, API, templates)
│   ├── migrations/             # Migrações do banco de dados
│   ├── static/                 # Manifest PWA e Service Worker
│   ├── templates/APP/          # Templates HTML (Dashboard, Lançamentos, Categorias, etc.)
│   ├── api_urls.py             # Rotas da API REST
│   ├── api_views.py            # ViewSets da API REST
│   ├── serializers.py          # Serializers DRF
│   ├── forms.py                # Formulários Django
│   ├── models.py               # Modelos (Receita, Despesa, Categoria, Fornecedor, DASN_SIMEI, etc.)
│   ├── tests.py                # Testes automatizados
│   ├── urls.py                 # Rotas web
│   └── views.py                # Views web e geração de relatórios
├── ELC_Contabil/               # Configurações do projeto Django (settings, urls, wsgi)
├── manage.py
├── requirements.txt
└── SUGESTOES_MELHORIAS.md      # Histórico e ideias de evolução
```

---

## 👤 Autor

**Eduardo Luparele** — [@Luparele](https://github.com/Luparele)
