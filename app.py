import streamlit as st
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus

DB = Path("vendabot.db")

def db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT,
            price REAL,
            commission REAL,
            category TEXT,
            notes TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    return conn

def money(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def generate_copy(name, category, price, commission, notes):
    price_text = money(price) if price is not None else "consulte o preço atual"
    detail = f" Categoria: {category}." if category else ""
    note = f" Informação adicional: {notes}." if notes else ""
    title = f"Confira: {name}"
    description = (
        f"Está procurando {name.lower()}? Confira os detalhes, veja as avaliações "
        f"e compare as condições antes de comprar.{detail}{note} "
        f"Preço informado: {price_text}. Disponibilidade e preço podem mudar; "
        f"confirme tudo na página da loja. Link de afiliado: [INSIRA SEU LINK AUTORIZADO]."
    )
    social = (
        f"🛍️ Achado para conferir: {name}!\n"
        f"Veja fotos, avaliações e detalhes na loja.\n"
        f"Preço cadastrado: {price_text} (pode mudar).\n"
        f"Confira aqui: [INSIRA SEU LINK AUTORIZADO]\n"
        f"#publi #afiliado"
    )
    image_prompt = (
        f"Crie uma imagem promocional quadrada, limpa e moderna para divulgar {name}. "
        f"Categoria: {category or 'não informada'}. Mostre o produto de forma fiel, "
        f"sem inventar características, marcas, descontos, avaliações ou preços. "
        f"Deixe espaço para inserir depois um título curto e uma chamada para conferir. "
        f"Não inclua logotipos falsos nem alegações não verificadas."
    )
    return title, description, social, image_prompt

def save_product(name, url, price, rate, category, notes):
    commission = price * rate / 100
    conn = db()
    conn.execute(
        """INSERT INTO products(name,url,price,commission,category,notes,created_at)
           VALUES(?,?,?,?,?,?,?)""",
        (name.strip(), url.strip(), price, commission, category.strip(),
         notes.strip(), datetime.now().isoformat(timespec="minutes"))
    )
    conn.commit()
    conn.close()
    return commission

st.set_page_config(page_title="VendaBot AI", page_icon="🛍️", layout="wide")
st.title("🛍️ VendaBot AI")
st.caption("Versão 2 • pesquisa assistida, análise e criação de anúncios")

with st.sidebar:
    st.header("Sobre o projeto")
    st.write("O VendaBot ajuda a pesquisar, organizar e preparar anúncios de produtos.")
    st.info(
        "A busca abre os resultados da Shopee no navegador. O app ainda não lê "
        "automaticamente preços, estoque ou comissões e não cria links de afiliado."
    )
    st.caption("Não informe senhas, documentos ou dados bancários.")

tab_search, tab_add, tab_saved = st.tabs(
    ["🔎 Caçar produtos", "➕ Analisar produto", "📚 Produtos salvos"]
)

with tab_search:
    st.subheader("Encontre produtos para avaliar")
    st.write(
        "Digite o que procura. O botão abre uma pesquisa na Shopee; depois confira "
        "manualmente preço, avaliações, vendedor, disponibilidade e regras."
    )
    with st.form("search_form"):
        keyword = st.text_input(
            "O que você quer encontrar?",
            placeholder="Ex.: suporte para notebook, fone bluetooth, organizador"
        )
        category_filter = st.selectbox(
            "Categoria",
            ["Todas", "Tecnologia", "Casa e decoração", "Beleza", "Acessórios",
             "Games", "Moda", "Papelaria", "Outras"]
        )
        search_clicked = st.form_submit_button("🔎 CAÇAR PRODUTOS", type="primary")
    if search_clicked:
        if not keyword.strip():
            st.warning("Digite o nome de um produto ou uma palavra-chave.")
        else:
            query = keyword.strip()
            if category_filter != "Todas":
                query = f"{query} {category_filter}"
            search_url = "https://shopee.com.br/search?keyword=" + quote_plus(query)
            st.success("Pesquisa pronta! Abra os resultados e escolha um produto para conferir.")
            st.link_button("Abrir resultados na Shopee", search_url)
            st.caption(
                "Esta é uma pesquisa assistida, não uma coleta automática. "
                "Nenhum preço, comissão ou avaliação foi verificado pelo VendaBot."
            )
    st.divider()
    st.subheader("Como transformar um resultado em oportunidade")
    st.markdown(
        "1. Abra os resultados da Shopee.\n"
        "2. Confira se o produto, vendedor, preço e avaliações são confiáveis.\n"
        "3. Copie o link da página do produto.\n"
        "4. Vá em **Analisar produto** e informe os dados confirmados.\n"
        "5. O VendaBot calcula uma estimativa e prepara um rascunho de divulgação."
    )

with tab_add:
    st.subheader("Cadastrar e analisar produto")
    with st.form("product_form"):
        name = st.text_input("Nome do produto", placeholder="Ex.: Suporte ajustável para notebook")
        url = st.text_input("Link da página do produto (opcional)")
        c1, c2 = st.columns(2)
        with c1:
            price = st.number_input("Preço anunciado (R$)", min_value=0.0, value=0.0, step=1.0)
        with c2:
            rate = st.number_input("Comissão estimada (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
        category = st.text_input("Categoria", placeholder="Ex.: Acessórios")
        notes = st.text_area(
            "Informações verificadas (opcional)",
            placeholder="Características confirmadas na página..."
        )
        submitted = st.form_submit_button("Analisar e salvar", type="primary")

    if submitted:
        if not name.strip():
            st.error("Informe o nome do produto.")
        else:
            commission = save_product(name, url, price, rate, category, notes)
            st.session_state["latest"] = {
                "name": name.strip(), "price": price, "commission": commission,
                "category": category.strip(), "notes": notes.strip()
            }
            st.success("Produto salvo e analisado!")

    item = st.session_state.get("latest")
    if item:
        st.divider()
        st.subheader("Resultado da análise")
        a, b, c = st.columns(3)
        a.metric("Preço cadastrado", money(item["price"]))
        b.metric("Comissão estimada por venda", money(item["commission"]))
        b.caption("Estimativa baseada no percentual informado; não é garantia de ganho.")
        c.metric("Categoria", item["category"] or "Não informada")
        title, description, social, image_prompt = generate_copy(
            item["name"], item["category"], item["price"],
            item["commission"], item["notes"]
        )
        st.markdown("#### Título sugerido")
        st.code(title)
        st.markdown("#### Descrição sugerida")
        st.code(description)
        st.markdown("#### Texto para rede social")
        st.code(social)
        st.markdown("#### Prompt para criar imagem promocional")
        st.code(image_prompt)
        st.caption(
            "Revise o texto. Use apenas informações confirmadas e seu link de afiliado "
            "válido quando tiver acesso ao programa."
        )

with tab_saved:
    st.subheader("Histórico de produtos")
    conn = db()
    rows = conn.execute(
        "SELECT id,name,url,price,commission,category,created_at "
        "FROM products ORDER BY id DESC"
    ).fetchall()
    conn.close()
    if not rows:
        st.info("Ainda não há produtos salvos. Pesquise ou cadastre o primeiro.")
    else:
        for row in rows:
            pid, pname, purl, pprice, pcomm, pcat, created = row
            with st.expander(f"{pname} • {money(pprice or 0)}"):
                st.write(f"**Comissão estimada:** {money(pcomm or 0)}")
                st.write(f"**Categoria:** {pcat or 'Não informada'}")
                st.write(f"**Cadastrado:** {created}")
                if purl:
                    st.write(f"**Link:** {purl}")
                if st.button("Excluir produto", key=f"del_{pid}"):
                    conn = db()
                    conn.execute("DELETE FROM products WHERE id=?", (pid,))
                    conn.commit()
                    conn.close()
                    st.rerun()
