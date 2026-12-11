# VendaBot AI — protótipo inicial

## O que esta versão faz
- Registra produtos informados manualmente.
- Calcula comissão estimada a partir do preço e percentual informado.
- Gera rascunhos de título, descrição, texto social e prompt para imagem.
- Guarda o histórico em SQLite.

## O que ainda não faz
- Não busca produtos automaticamente na Shopee.
- Não cria links de afiliado.
- Não publica anúncios automaticamente.
- Não confirma preços, estoque ou percentuais de comissão.

Essas funções dependem de acesso autorizado às ferramentas oficiais da plataforma e de integrações futuras.

## Executar para testar
Requer Python 3.10 ou superior.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

O painel abrirá no navegador.

## Hospedagem em nuvem
O projeto pode ser publicado em um serviço compatível com Streamlit. Antes de escolher o provedor, confira idade mínima, termos, privacidade, limites gratuitos e persistência de arquivos. SQLite local pode não ser persistente em algumas hospedagens; para produção, use banco de dados gerenciado.

## Segurança e conformidade
- Não coloque senhas, documentos ou dados bancários no app.
- Use apenas links e APIs oficiais/autorizadas.
- Identifique claramente conteúdos publicitários e links de afiliado.
- Confira preço, estoque, características e regras antes de divulgar.
- Menores de idade devem respeitar os requisitos de cada plataforma e contar com responsável quando necessário.
