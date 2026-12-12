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
            name TEXT NOT NULL, url TEXT, price REAL, commission_rate REAL,
            commission_value REAL, category TEXT, rating REAL, reviews INTEGER,
            notes TEXT, score INTEGER, created_at TEXT
        )
    """)
    conn.commit()
    return conn

def money(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def score_product(price, rate, rating, reviews):
    score = 0
    # Pontuação indicativa; não representa garantia de vendas.
    if price > 0:
        score += 15
        if price <= 50: score += 15
        elif price <= 150: score += 12
        elif price <= 300: score += 8
        else: score += 4
    if rate > 0:
        score += min(25, int(rate * 2.5))
    if rating > 0:
        score += min(25, int(rating * 5))
    if reviews > 0:
        score += 10 if reviews >= 100 else 6 if reviews >= 20 else 3
    return min(score, 100)

def recommendation(score):
    if score >= 75: return "Boa oportunidade para investigar"
    if score >= 50: return "Oportunidade intermediária"
    return "Precisa de mais análise"

st.set_page_config(page_title="VendaBot AI v3", page_icon="🛍️", layout="wide")
st.title("🛍️ VendaBot AI")
st.caption("Versão 3 • pesquisa assistida e análise de oportunidades")

with st.sidebar:
    st.header("Sobre esta versão")
    st.write("A busca abre a pesquisa da loja. O app ainda não coleta automaticamente preços, avaliações ou comissões.")
    st.info("A coleta automática exige integração/API oficial autorizada da Shopee. Não use robôs de raspagem nem informe senhas.")
    st.caption("Preço, avaliação e comissão devem ser conferidos na página oficial. Pontuação é apenas indicativa.")

tab_search, tab_analyze, tab_saved = st.tabs(["🔎 Buscar produtos", "📊 Analisar produto", "📚 Produtos salvos"])

with tab_search:
    st.subheader("Pesquisar na Shopee")
    keyword = st.text_input("O que você quer encontrar?", placeholder="Ex.: fone bluetooth")
    category = st.selectbox("Categoria", ["Todas", "Eletrônicos", "Casa", "Moda", "Beleza", "Esportes", "Acessórios"])
    if st.button("🔎 BUSCAR NA SHOPEE", type="primary"):
        if keyword.strip():
            url = "https://shopee.com.br/search?keyword=" + quote_plus(keyword.strip())
            st.link_button("Abrir resultados da Shopee", url)
            st.caption("Depois confira os dados do anúncio e cadastre-os na aba Analisar produto.")
        else:
            st.warning("Digite o nome de um produto para pesquisar.")

with tab_analyze:
    st.subheader("Cadastrar dados do anúncio")
    st.write("Preencha com informações que você conferiu na página do produto.")
    with st.form("product_form"):
        name = st.text_input("Nome do produto")
        url = st.text_input("Link do produto")
        c1, c2 = st.columns(2)
        with c1:
            price = st.number_input("Preço atual (R$)", min_value=0.0, value=0.0, step=1.0)
            rate = st.number_input("Comissão (%) — se conhecida", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
        with c2:
            rating = st.number_input("Nota do produto (0 a 5)", min_value=0.0, max_value=5.0, value=0.0, step=0.1)
            reviews = st.number_input("Quantidade de avaliações", min_value=0, value=0, step=1)
        cat = st.text_input("Categoria")
        notes = st.text_area("Informações verificadas")
        submitted = st.form_submit_button("ANALISAR E SALVAR", type="primary")

    if submitted:
        if not name.strip():
            st.error("Informe o nome do produto.")
        else:
            commission = price * rate / 100
            score = score_product(price, rate, rating, reviews)
            conn = db()
            conn.execute("""
                INSERT INTO products(name,url,price,commission_rate,commission_value,category,rating,reviews,notes,score,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)
            """, (name.strip(), url.strip(), price, rate, commission, cat.strip(), rating, reviews, notes.strip(), score, datetime.now().isoformat(timespec="minutes")))
            conn.commit()
            conn.close()
            st.session_state["latest"] = {
                "name": name.strip(), "price": price, "rate": rate, "commission": commission,
                "rating": rating, "reviews": reviews, "category": cat.strip(), "notes": notes.strip(), "score": score
            }
            st.success("Produto analisado e salvo!")

    item = st.session_state.get("latest")
    if item:
        st.divider()
        st.subheader("Resultado")
        a, b, c = st.columns(3)
        a.metric("Preço informado", money(item["price"]))
        b.metric("Comissão estimada", money(item["commission"]))
        c.metric("Pontuação indicativa", f'{item["score"]}/100')
        st.write("**Avaliação:** " + recommendation(item["score"]))
        st.caption("A comissão só é uma estimativa quando a taxa foi informada. Não é promessa de ganho.")
        st.markdown("**Texto sugerido para divulgação**")
        promo = f'🛍️ Confira {item["name"]}! Veja fotos, avaliações e condições atualizadas na página da loja.\\n{item["notes"]}\\nLink: {item["url"] or "[adicione seu link autorizado]"}\\n#publi #afiliado'
        st.code(promo)
        st.caption("Revise o texto e identifique publicidade/afiliado conforme as regras da plataforma.")

with tab_saved:
    st.subheader("Histórico de produtos")
    conn = db()
    rows = conn.execute("SELECT id,name,url,price,commission_value,score,created_at FROM products ORDER BY id DESC").fetchall()
    conn.close()
    if not rows:
        st.info("Nenhum produto salvo ainda.")
    else:
        for row in rows:
            pid, pname, purl, pprice, pcomm, pscore, created = row
            with st.expander(f"{pname} • {money(pprice or 0)} • Nota {pscore}/100"):
                st.write(f"Comissão estimada: {money(pcomm or 0)}")
                st.write(f"Cadastro: {created}")
                if purl: st.write(purl)
                if st.button("Excluir produto", key=f"del_{pid}"):
                    conn = db()
                    conn.execute("DELETE FROM products WHERE id=?", (pid,))
                    conn.commit()
                    conn.close()
                    st.rerun()
