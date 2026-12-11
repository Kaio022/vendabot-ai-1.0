import streamlit as st
import sqlite3
from datetime import datetime
from pathlib import Path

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
    comm_text = money(commission) if commission is not None else "a confirmar"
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
    return title, description, social, image_prompt, comm_text

st.set_page_config(page_title="VendaBot AI", page_icon="🛍️", layout="wide")
st.title("🛍️ VendaBot AI")
st.caption("Primeira versão • painel de pesquisa e criação de anúncios para afiliados")

with st.sidebar:
    st.header("Sobre o projeto")
    st.write("Esta versão é um protótipo. Os dados de produto e comissão são informados manualmente.")
    st.info("Não conecta nem publica automaticamente na Shopee. Use somente links e recursos de afiliado autorizados.")
    st.caption("Não insira senhas, documentos ou dados bancários aqui.")

tab1, tab2 = st.tabs(["➕ Analisar produto", "📚 Produtos salvos"])

with tab1:
    st.subheader("Cadastrar oportunidade")
    with st.form("product_form"):
        name = st.text_input("Nome do produto", placeholder="Ex.: Suporte ajustável para notebook")
        url = st.text_input("Link da página do produto (opcional)")
        c1, c2 = st.columns(2)
        with c1:
            price = st.number_input("Preço anunciado (R$)", min_value=0.0, value=0.0, step=1.0)
        with c2:
            rate = st.number_input("Comissão estimada (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
        category = st.text_input("Categoria", placeholder="Ex.: Acessórios")
        notes = st.text_area("Informações verificadas (opcional)", placeholder="Características confirmadas na página...")
        submitted = st.form_submit_button("Analisar e salvar", type="primary")

    if submitted:
        if not name.strip():
            st.error("Informe o nome do produto.")
        else:
            commission = price * rate / 100
            conn = db()
            conn.execute(
                "INSERT INTO products(name,url,price,commission,category,notes,created_at) VALUES(?,?,?,?,?,?,?)",
                (name.strip(), url.strip(), price, commission, category.strip(), notes.strip(), datetime.now().isoformat(timespec="minutes"))
            )
            conn.commit()
            conn.close()
            st.session_state["latest"] = {
                "name": name.strip(), "price": price, "commission": commission,
                "category": category.strip(), "notes": notes.strip()
            }
            st.success("Produto salvo e analisado!")

    item = st.session_state.get("latest")
    if item:
        st.divider()
        st.subheader("Resultado da análise")
        commission = item["commission"]
        a, b, c = st.columns(3)
        a.metric("Preço cadastrado", money(item["price"]))
        b.metric("Comissão estimada por venda", money(commission))
        b.caption("Estimativa, não garantia de ganho.")
        c.metric("Categoria", item["category"] or "Não informada")
        title, description, social, image_prompt, _ = generate_copy(
            item["name"], item["category"], item["price"], commission, item["notes"]
        )
        st.markdown("#### Título sugerido")
        st.code(title)
        st.markdown("#### Descrição sugerida")
        st.code(description)
        st.markdown("#### Texto para rede social")
        st.code(social)
        st.markdown("#### Prompt para criar imagem promocional")
        st.code(image_prompt)
        st.caption("O texto é um rascunho automático. Revise informações, regras de divulgação e inclua apenas seu link de afiliado válido.")

with tab2:
    st.subheader("Histórico")
    conn = db()
    rows = conn.execute(
        "SELECT id,name,url,price,commission,category,created_at FROM products ORDER BY id DESC"
    ).fetchall()
    conn.close()
    if not rows:
        st.info("Ainda não há produtos salvos. Cadastre o primeiro na aba anterior.")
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
