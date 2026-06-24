import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import os



# =========================
# CONFIG
# =========================
st.set_page_config(page_title="WMS Lynus", layout="wide")

DB_PATH = "wms.db"
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()

# =========================
# BANCO DE DADOS
# =========================

cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT UNIQUE,
    senha TEXT,
    nivel TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS estoque (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT,
    produto TEXT,
    endereco TEXT,
    quantidade INTEGER,
    data_recebimento TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS historico (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT,
    acao TEXT,
    produto TEXT,
    endereco TEXT,
    quantidade INTEGER,
    data_hora TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS historico_movimentacao (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data_hora TEXT,
    codigo TEXT,
    produto TEXT,
    origem TEXT,
    destino TEXT,
    quantidade INTEGER
)
""")

cursor.execute("SELECT * FROM usuarios WHERE usuario='admin'")
if not cursor.fetchone():
    cursor.execute("""
        INSERT INTO usuarios (usuario, senha, nivel)
        VALUES ('admin','admin','ADMIN')
    """)
    conn.commit()

conn.commit()

# ADMIN padrão
cursor.execute("SELECT * FROM usuarios WHERE usuario='admin'")
if not cursor.fetchone():
    cursor.execute("INSERT INTO usuarios (usuario, senha, nivel) VALUES ('admin','admin','ADMIN')")
    conn.commit()

# =========================
# =========================
# Funções auxiliares
# =========================

import streamlit as st
from pathlib import Path

def mostrar_logo():
    base_dir = Path(__file__).resolve().parent
    logo_path = base_dir / "logo.png"

    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)
    else:
        st.markdown("## 📦 WMS LYNUS")


def registrar_historico(usuario, acao, produto="", endereco="", quantidade=0):
    data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO historico
        (usuario, acao, produto, endereco, quantidade, data_hora)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        usuario,
        acao,
        produto,
        endereco,
        quantidade,
        data_hora
    ))

    conn.commit()


def listar_estoque():
    try:
        return pd.read_sql("""
            SELECT
                codigo,
                produto,
                endereco,
                quantidade
            FROM estoque
        """, conn)

    except Exception as e:
        print("Erro estoque:", e)
        return pd.DataFrame()


def listar_historico_recebimento():
    try:

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            AND name='historico_recebimento'
        """)

        tabela_existe = cursor.fetchone()

        if tabela_existe:

            return pd.read_sql("""
                SELECT *
                FROM historico_recebimento
                ORDER BY data_hora DESC
            """, conn)

        else:

            return pd.read_sql("""
                SELECT
                    id,
                    usuario,
                    produto,
                    endereco,
                    quantidade,
                    data_hora
                FROM historico
                WHERE acao LIKE '%Receb%'
                ORDER BY data_hora DESC
            """, conn)

    except Exception as e:

        print("Erro histórico recebimento:", e)

        return pd.DataFrame(
            columns=[
                "id",
                "usuario",
                "produto",
                "endereco",
                "quantidade",
                "data_hora"
            ]
        )


def listar_historico_movimentacao():
    try:
        return pd.read_sql("""
            SELECT *
            FROM historico_movimentacao
            ORDER BY data_hora DESC
        """, conn)

    except Exception as e:

        print("Erro histórico movimentação:", e)

        return pd.DataFrame(
            columns=[
                "id",
                "data_hora",
                "codigo",
                "produto",
                "origem",
                "destino",
                "quantidade"
            ]
        )


def listar_usuarios():
    try:
        return pd.read_sql("""
            SELECT
                id,
                usuario,
                nivel
            FROM usuarios
        """, conn)

    except Exception as e:
        print("Erro usuários:", e)
        return pd.DataFrame()
# =========================
# Configuração página
# =========================
st.set_page_config(page_title="WMS Lynus", layout="wide")

# =========================
# Sessão de login
# =========================

if "logado" not in st.session_state:
    st.session_state["logado"] = False
if "usuario" not in st.session_state:
    st.session_state["usuario"] = ""
if "nivel" not in st.session_state:
    st.session_state["nivel"] = ""

if not st.session_state["logado"]:
    st.title("🔒 Login WMS Lynus")
    usuario_input = st.text_input("Usuário")
    senha_input = st.text_input("Senha", type="password")
    if st.button("Entrar"):
        cursor.execute("SELECT usuario,nivel FROM usuarios WHERE usuario=? AND senha=?", (usuario_input, senha_input))
        resultado = cursor.fetchone()
        if resultado:
            st.session_state["logado"] = True
            st.session_state["usuario"] = resultado[0]
            st.session_state["nivel"] = resultado[1]
            st.success(f"Bem-vindo {resultado[0]}! Nível: {resultado[1]}")
        else:
            st.error("Usuário ou senha incorretos")
    st.stop()

# =========================
# Inicialização do session_state
# =========================
if "menu_escolha" not in st.session_state:
    st.session_state["menu_escolha"] = None

# =========================
# SIDEBAR ESTILO DASHBOARD FUNCIONAL
# =========================
with st.sidebar:
    st.markdown("## 📦 WMS LYNUS", unsafe_allow_html=True)
    
    # Logo
    logo_path = os.path.join("WMS", "logo.png")
    if os.path.exists(logo_path):
        st.image(logo_path, use_container_width=True)
    
    st.markdown("---")

    # Usuário
    usuario = st.session_state.get("usuario", "usuario_simples")
    nivel = st.session_state.get("nivel", "usuario_simples")
    st.markdown(f"### 👤 {usuario}")
    st.info(f"🔑 Nível: **{nivel}**", icon="🔐")
    
    st.markdown("---")

    # Menu
    permissoes = {
        "ADMIN": ["📊 Dashboard","📦 Estoque","📥 Recebimento","🔄 Movimentação",
                  "📜 Histórico","👤 Usuários","🗺️ Mapa de Endereços","📋 Contagem de Estoque","📦 Cadastro"],
        "Andrei": ["📊 Dashboard","📦 Estoque","📥 Recebimento","🔄 Movimentação","🗺️ Mapa de Endereços","📋 Contagem de Estoque"],
        "usuario_simples": ["📊 Dashboard","📜 Histórico"]
    }
    menu_disponivel = permissoes.get(nivel, ["📊 Dashboard"])
    
    st.markdown("### 📋 Menu")

    cores = ["#4CAF50", "#2196F3", "#FF9800", "#9C27B0", "#F44336", "#00BCD4", "#8BC34A", "#FF5722", "#607D8B"]

    # Criando cards clicáveis via st.button
    for i, item in enumerate(menu_disponivel):
        cor = cores[i % len(cores)]
        if st.button(item, key=f"menu_{i}", use_container_width=True):
            st.session_state["menu_escolha"] = item
      
    # Botão Sair
    if st.button("🚪 Sair", use_container_width=True):
        st.session_state["logado"] = False
        st.rerun()

# =========================
# Aba selecionada
# =========================
choice = st.session_state["menu_escolha"] or menu_disponivel[0]

if choice not in menu_disponivel:
    st.warning("❌ Você não tem permissão para acessar esta aba.")
    st.stop()

st.markdown(f"# {choice}")




# ABA CONTAGEM DE ESTOQUE
# =========================
if choice == "📋 Contagem de Estoque":

    st.subheader("📦 Conferência de Estoque por Produto")

    # Seleção do produto
    codigo_busca = st.text_input("Digite o código do produto para conferir")
    
    if codigo_busca:
        # Busca no estoque do sistema
        df_estoque = listar_estoque()
        df_produto = df_estoque[df_estoque["codigo"].astype(str).str.strip() == codigo_busca.strip()]
        
        if df_produto.empty:
            st.warning("Produto não encontrado no estoque")
        else:
            st.info(f"Produto: {df_produto.iloc[0]['produto']}")
            st.dataframe(df_produto[["endereco", "quantidade"]], use_container_width=True)
            
            # Importar tabela de contagem física
            arquivo_contagem = st.file_uploader("Importar tabela de conferência (.xlsx)", type=["xlsx"])
            if arquivo_contagem:
                df_contagem = pd.read_excel(arquivo_contagem)
                df_contagem.columns = df_contagem.columns.str.upper().str.strip()
                
                if "CODIGO" not in df_contagem.columns or "QUANTIDADE_CONTADA" not in df_contagem.columns:
                    st.error("O arquivo deve ter as colunas: CODIGO e QUANTIDADE_CONTADA")
                else:
                    # Filtra apenas o código do produto
                    df_contagem_produto = df_contagem[df_contagem["CODIGO"].astype(str).str.strip() == codigo_busca.strip()]
                    
                    if df_contagem_produto.empty:
                        st.warning("Produto não encontrado na tabela de contagem")
                    else:
                        # Soma quantidades por endereço (se houver coluna ENDERECO na contagem)
                        if "ENDERECO" in df_contagem_produto.columns:
                            df_contagem_agrupada = df_contagem_produto.groupby("ENDERECO")["QUANTIDADE_CONTADA"].sum().reset_index()
                        else:
                            # Se não houver endereço, considera total
                            df_contagem_agrupada = pd.DataFrame({
                                "ENDERECO": ["TOTAL"],
                                "QUANTIDADE_CONTADA": [df_contagem_produto["QUANTIDADE_CONTADA"].sum()]
                            })
                        
                        # Merge estoque x contagem
                        df_merge = pd.merge(df_produto, df_contagem_agrupada, how="left", left_on="endereco", right_on="ENDERECO")
                        df_merge["QUANTIDADE_CONTADA"] = df_merge["QUANTIDADE_CONTADA"].fillna(0)
                        df_merge["DIFERENCA"] = df_merge["QUANTIDADE_CONTADA"] - df_merge["quantidade"]
                        
                        # Função para colorir diferença
                        def color_diff(val):
                            if val < -10:
                                return 'background-color: #ff6961'  # vermelho
                            elif val < -5:
                                return 'background-color: #fdfd96'  # amarelo
                            elif val < 0:
                                return 'background-color: #77dd77'  # verde
                            elif val > 0:
                                return 'background-color: #add8e6'  # azul claro
                            else:
                                return ''
                        
                        st.subheader("📊 Comparativo por Endereço")
                        st.dataframe(df_merge[["endereco", "quantidade", "QUANTIDADE_CONTADA", "DIFERENCA"]]
                                     .style.applymap(color_diff, subset=["DIFERENCA"]),
                                     use_container_width=True)
                        
                        # Sugestão de conferência
                        st.subheader("⚠️ Sugestão de conferência")
                        diff_total = df_merge["DIFERENCA"].sum()
                        if diff_total != 0:
                            st.warning(f"O produto '{df_produto.iloc[0]['produto']}' apresenta diferença total de {abs(diff_total)} unidade(s). Recomenda-se conferência física.")
                        else:
                            st.success("Sem diferenças. Estoque conferido corretamente!")

# -------------------------
# BLOCO DE SEGURANÇA
# -------------------------
# impede acessar aba não permitida
if choice not in menu_disponivel:
    st.warning("❌ Você não tem permissão para acessar esta aba.")
    st.stop()

# -------------------------
# TÍTULO DA PÁGINA
# -------------------------

from datetime import datetime, timedelta
import pandas as pd
import streamlit as st

if choice == "📊 Dashboard":
    import plotly.express as px

    st.markdown("""
    <style>
    .kpi-card {
        background: #111827;
        padding: 18px;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.2);
    }
    .kpi-title { font-size: 13px; opacity: 0.7; }
    .kpi-value { font-size: 24px; font-weight: bold; margin-top: 5px; }
    </style>
    """, unsafe_allow_html=True)

    st.title("📊 WMS - Painel Executivo Inteligente")

    # =========================
    # LOAD
    # =========================
    @st.cache_data
    def load():
        estoque = listar_estoque()
        rec = listar_historico_recebimento()
        mov = listar_historico_movimentacao()
        return estoque, rec, mov

    df_estoque, hist_rec, hist_mov = load()

    # =========================
    # TRATAMENTO
    # =========================
    if not df_estoque.empty:
        df_estoque["quantidade"] = (
            pd.to_numeric(df_estoque["quantidade"], errors="coerce")
            .fillna(0)
            .astype(int)
        )

    for df in [hist_rec, hist_mov]:
        if not df.empty:
            df["data_hora"] = pd.to_datetime(df["data_hora"], errors="coerce")

    hoje = datetime.now().date()

    # =========================
    # KPIs
    # =========================
    total_prod = df_estoque["codigo"].nunique() if not df_estoque.empty else 0
    total_qtd = df_estoque["quantidade"].sum() if not df_estoque.empty else 0
    enderecos = df_estoque["endereco"].nunique() if not df_estoque.empty else 0
    criticos = (df_estoque["quantidade"] < 10).sum() if not df_estoque.empty else 0

    mov_hoje = hist_mov[hist_mov["data_hora"].dt.date == hoje].shape[0] if not hist_mov.empty else 0
    rec_hoje = hist_rec[hist_rec["data_hora"].dt.date == hoje].shape[0] if not hist_rec.empty else 0

    # =========================
    # KPI CARDS (MODERNO)
    # =========================
    c1, c2, c3, c4, c5, c6 = st.columns(6)

    def kpi(col, title, value):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

    kpi(c1, "Produtos", total_prod)
    kpi(c2, "Estoque Total", total_qtd)
    kpi(c3, "Endereços", enderecos)
    kpi(c4, "Críticos", criticos)
    kpi(c5, "Mov. Hoje", mov_hoje)
    kpi(c6, "Rec. Hoje", rec_hoje)

    st.divider()

    # =========================
    # LAYOUT EXECUTIVO
    # =========================
    tab1, tab2, tab3 = st.tabs(["📦 Estoque", "📊 Analytics", "📜 Histórico"])

    # =========================
    # ESTOQUE
    # =========================
    with tab1:
        st.subheader("📦 Visão de Estoque")

        if not df_estoque.empty:
            df_estoque["status"] = df_estoque["quantidade"].apply(
                lambda x: "CRÍTICO" if x < 10 else "OK"
            )

            st.dataframe(df_estoque, use_container_width=True)

        else:
            st.warning("Sem dados")

    # =========================
    # ANALYTICS (GRÁFICOS PROFISSIONAIS)
    # =========================
    with tab2:
        st.subheader("📊 Inteligência do Estoque")

        if not df_estoque.empty:

            top_prod = df_estoque.groupby("produto")["quantidade"].sum().nlargest(10).reset_index()
            fig1 = px.bar(top_prod, x="produto", y="quantidade", title="Top 10 Produtos")
            st.plotly_chart(fig1, use_container_width=True)

            top_end = df_estoque.groupby("endereco")["quantidade"].sum().nlargest(10).reset_index()
            fig2 = px.bar(top_end, x="endereco", y="quantidade", title="Ocupação por Endereço")
            st.plotly_chart(fig2, use_container_width=True)

            pie = df_estoque.copy()
            pie["status"] = pie["quantidade"].apply(lambda x: "OK" if x >= 10 else "CRÍTICO")
            fig3 = px.pie(pie, names="status", title="Status do Estoque")
            st.plotly_chart(fig3, use_container_width=True)

    # =========================
    # HISTÓRICO
    # =========================
    with tab3:
        st.subheader("📜 Atividade do Sistema")

        cA, cB = st.columns(2)

        with cA:
            st.markdown("### 📥 Recebimentos")
            st.dataframe(hist_rec.sort_values("data_hora", ascending=False), use_container_width=True)

        with cB:
            st.markdown("### 🔄 Movimentações")
            st.dataframe(hist_mov.sort_values("data_hora", ascending=False), use_container_width=True)

# =========================
if choice == "📦 Estoque":

    st.title("LYNUS")

    df = listar_estoque()

    if df.empty:
        st.warning("Nenhum produto encontrado.")
        st.stop()

    df["quantidade"] = pd.to_numeric(
        df["quantidade"],
        errors="coerce"
    ).fillna(0)

    df = df[df["quantidade"] > 0]

    # =========================
    # KPIs EXECUTIVOS
    # =========================

    total_produtos = df["codigo"].nunique()
    total_itens = int(df["quantidade"].sum())
    total_enderecos = df["endereco"].nunique()
    criticos = len(df[df["quantidade"] < 10])

    ocupados = df["endereco"].nunique()

    try:
        conn_end = sqlite3.connect("enderecos.db")
        total_posicoes = pd.read_sql(
            "SELECT COUNT(*) total FROM enderecos",
            conn_end
        )["total"][0]
        conn_end.close()
    except:
        total_posicoes = ocupados

    ocupacao = round(
        (ocupados / total_posicoes) * 100,
        1
    ) if total_posicoes else 0

    st.markdown("### 📊 Visão Geral")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("📦 Produtos", total_produtos)
    c2.metric("📊 Itens", f"{total_itens:,}")
    c3.metric("📍 Endereços", total_enderecos)
    c4.metric("⚠️ Críticos", criticos)
    c5.metric("🏭 Ocupação", f"{ocupacao}%")

    st.divider()

    # =========================
    # PESQUISA GLOBAL
    # =========================

    busca = st.text_input(
        "",
        placeholder="🔍 Escaneie ou digite código, descrição ou endereço..."
    )

    df_filtrado = df.copy()

    if busca:

        df_filtrado = df[
            df["codigo"].astype(str).str.contains(
                busca,
                case=False,
                na=False
            )
            |
            df["produto"].astype(str).str.contains(
                busca,
                case=False,
                na=False
            )
            |
            df["endereco"].astype(str).str.contains(
                busca,
                case=False,
                na=False
            )
        ]

    # =========================
    # CONSULTA PREMIUM
    # =========================

    if busca and not df_filtrado.empty:

        produto = df_filtrado.iloc[0]["produto"]
        codigo = df_filtrado.iloc[0]["codigo"]

        qtd_total = int(
            df_filtrado["quantidade"].sum()
        )

        end_total = (
            df_filtrado["endereco"]
            .nunique()
        )

        st.success("Produto encontrado")

        st.markdown(f"""
        ### 📦 {produto}

        **Código:** {codigo}

        **Quantidade Total:** {qtd_total}

        **Endereços:** {end_total}
        """)

        st.dataframe(
            df_filtrado[
                [
                    "endereco",
                    "quantidade"
                ]
            ].sort_values(
                "quantidade",
                ascending=False
            ),
            use_container_width=True
        )

    st.divider()

    # =========================
    # TABS
    # =========================

    tab1, tab2, tab3, tab4 = st.tabs([
        "📦 Estoque",
        "⚠️ Alertas",
        "📈 Analytics",
        "🏭 Ocupação"
    ])

    # =========================
    # ESTOQUE
    # =========================

    with tab1:

        st.subheader("📋 Estoque Atual")

        st.dataframe(
            df_filtrado.sort_values(
                "quantidade",
                ascending=False
            ),
            use_container_width=True,
            height=600
        )

    # =========================
    # ALERTAS
    # =========================

    with tab2:

        criticos_df = df[
            df["quantidade"] < 10
        ]

        if criticos_df.empty:
            st.success(
                "Nenhum produto crítico."
            )
        else:

            st.error(
                f"{len(criticos_df)} produtos críticos encontrados."
            )

            st.dataframe(
                criticos_df.sort_values(
                    "quantidade"
                ),
                use_container_width=True
            )

    # =========================
    # ANALYTICS
    # =========================

    with tab3:

        import plotly.express as px

        top_prod = (
            df.groupby("produto")
            ["quantidade"]
            .sum()
            .nlargest(10)
            .reset_index()
        )

        fig = px.bar(
            top_prod,
            x="quantidade",
            y="produto",
            orientation="h",
            title="Top 10 Produtos"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # =========================
    # OCUPAÇÃO
    # =========================

    with tab4:

        try:

            conn_end = sqlite3.connect(
                "enderecos.db"
            )

            df_end = pd.read_sql(
                """
                SELECT *
                FROM enderecos
                """,
                conn_end
            )

            conn_end.close()

            df_end["ocupado"] = (
                df_end["endereco"]
                .isin(df["endereco"])
            )

            resumo = (
                df_end.groupby("corredor")
                ["ocupado"]
                .sum()
                .reset_index()
            )

            fig2 = px.bar(
                resumo,
                x="corredor",
                y="ocupado",
                title="Ocupação por Corredor"
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        except Exception as e:

            st.warning(
                "Não foi possível gerar o mapa de ocupação."
            )

    st.divider()

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "📥 Exportar Estoque",
        csv,
        "estoque.csv",
        "text/csv"
    ) 


if choice == "📥 Recebimento":
    st.subheader("📥 Recebimento de Produtos")

    # Inicializa session_state
    if "recebimento" not in st.session_state:
        st.session_state["recebimento"] = {
            "codigo": "",
            "descricao": "",
            "quantidade": 1,
            "corredor": "",
            "endereco": "",
            "lote": "",
            "data": datetime.now().date()
        }

    col1, col2 = st.columns([2,3])

    # -------------------------
    # COLUNA 1
    # -------------------------
    with col1:
        codigo_input = st.text_input(
            "Código de Barras",
            value=st.session_state["recebimento"]["codigo"]
        ).strip()
        st.session_state["recebimento"]["codigo"] = codigo_input

        descricao = ""
        if codigo_input:
            try:
                codigo_input_num = int(codigo_input)
            except:
                codigo_input_num = codigo_input

            df_produto = pd.read_sql(
                "SELECT * FROM produtos WHERE codigo_barras=? LIMIT 1",
                conn,
                params=(codigo_input_num,)
            )

            if not df_produto.empty:
                descricao = df_produto.iloc[0]["descricao"]

        st.session_state["recebimento"]["descricao"] = descricao
        st.text_input("Descrição do Produto", value=descricao, disabled=True)

        quantidade = st.number_input(
            "Quantidade",
            min_value=1,
            value=st.session_state["recebimento"]["quantidade"]
        )
        st.session_state["recebimento"]["quantidade"] = quantidade

        lote = st.text_input(
            "Lote / Nº Processo",
            value=st.session_state["recebimento"]["lote"]
        )
        st.session_state["recebimento"]["lote"] = lote

        # -------------------------
        # NOVO CAMPO DE DATA
        # -------------------------
        data_recebimento = st.date_input(
            "Data de Recebimento",
            value=st.session_state["recebimento"].get("data", datetime.now().date())
        )
        st.session_state["recebimento"]["data"] = data_recebimento

    # -------------------------
    # COLUNA 2 (ENDEREÇOS)
    # -------------------------
    with col2:
        conn_end = sqlite3.connect("enderecos.db")
        df_enderecos = pd.read_sql(
            "SELECT corredor, coluna, andar, posicao, endereco FROM enderecos",
            conn_end
        )
        conn_end.close()

        df_estoque = pd.read_sql(
            "SELECT endereco, COUNT(*) as ocupacao FROM estoque GROUP BY endereco",
            conn
        )

        if df_enderecos.empty:
            st.warning("Não há endereços cadastrados")
        else:
            df_enderecos['ocupado'] = df_enderecos['endereco'].isin(df_estoque['endereco'])
            df_livres = df_enderecos[df_enderecos['ocupado'] == False]
            df_livres = df_livres.sort_values(['corredor','coluna','andar','posicao'])
            corredores = df_livres['corredor'].unique()

            corredor = st.selectbox(
                "Corredor",
                [""] + list(corredores),
                index=0
            )
            st.session_state["recebimento"]["corredor"] = corredor

            endereco_selecionado = st.session_state["recebimento"]["endereco"]

            if endereco_selecionado:
                st.success(f"Endereço selecionado: {endereco_selecionado}")
                if st.button("🔄 Trocar Endereço"):
                    st.session_state["recebimento"]["endereco"] = ""
                    st.rerun()
            else:
                if corredor:
                    df_corr = df_livres[df_livres['corredor'] == corredor]
                    if df_corr.empty:
                        st.warning("Não há endereços livres neste corredor")
                    else:
                        max_cols = 6
                        enderecos = df_corr['endereco'].tolist()
                        for i in range(0, len(enderecos), max_cols):
                            row_ends = enderecos[i:i+max_cols]
                            cols = st.columns(len(row_ends))
                            for j, end in enumerate(row_ends):
                                with cols[j]:
                                    unique_key = f"{i}_{j}_{hash(end)}"
                                    if st.button(end, key=unique_key):
                                        st.session_state["recebimento"]["endereco"] = end
                                        st.rerun()

    # -------------------------
    # CONFIRMAR
    # -------------------------
    endereco_selecionado = st.session_state["recebimento"]["endereco"]

    if st.button("Confirmar Recebimento"):
        if not codigo_input:
            st.error("Informe o código!")
        elif not descricao:
            st.error("Produto não encontrado!")
        elif not endereco_selecionado:
            st.error("Selecione um endereço!")
        elif quantidade <= 0:
            st.error("Quantidade inválida!")
        else:
            cursor.execute(
                "SELECT COUNT(*) FROM estoque WHERE endereco=?",
                (endereco_selecionado,)
            )
            ocupado = cursor.fetchone()[0]

            if ocupado > 0:
                st.error("Este endereço já possui produto!")
            else:
                # 🔥 Inserindo a data diretamente no estoque
                cursor.execute(
                    "INSERT INTO estoque (codigo, produto, endereco, quantidade, data_recebimento) VALUES (?,?,?,?,?)",
                    (codigo_input, descricao, endereco_selecionado, quantidade, data_recebimento.strftime("%Y-%m-%d"))
                )

                cursor.execute(
                    "INSERT INTO historico_recebimento (data_hora, codigo, produto, processo, quantidade) VALUES (?,?,?,?,?)",
                    (data_recebimento.strftime("%Y-%m-%d"), codigo_input, descricao, lote, quantidade)
                )

                conn.commit()

                st.success(f"{quantidade} unidade(s) armazenadas em {endereco_selecionado}")

                st.session_state["recebimento"] = {
                    "codigo": "",
                    "descricao": "",
                    "quantidade": 1,
                    "corredor": "",
                    "endereco": "",
                    "lote": "",
                    "data": datetime.now().date()
                }

                st.rerun()



# MOVIMENTAÇÃO
# =========================
if choice == "🔄 Movimentação":
    
    tipo_mov = st.radio("Tipo de movimentação:", ["Interna (entre endereços)", "Saída (para pulmão/expedição)"])
    codigo = st.text_input("Código do produto para movimentação")
    
    if codigo:
        # Consulta estoque com data por endereço
        df_produto = pd.read_sql(
            """
            SELECT codigo, produto, endereco, quantidade, data_recebimento
            FROM estoque
            WHERE codigo=? AND quantidade>0
            ORDER BY data_recebimento ASC
            """,
            conn, params=(str(codigo).strip(),)
        )

        if df_produto.empty:
            st.warning("Produto não encontrado ou sem estoque disponível")
        else:
            st.dataframe(df_produto[['codigo','produto','endereco','quantidade','data_recebimento']], use_container_width=True)
            
            produto = df_produto.iloc[0]["produto"]
            endereco_sugerido = df_produto.iloc[0]["endereco"]
            data_sugerida = df_produto.iloc[0]["data_recebimento"]

            if tipo_mov == "Interna (entre endereços)":
                origem = st.selectbox(
                    "Endereço origem",
                    df_produto["endereco"].unique(),
                    index=df_produto["endereco"].tolist().index(endereco_sugerido)
                )

                data_origem = df_produto[df_produto['endereco'] == origem].iloc[0]['data_recebimento']
                if data_origem != data_sugerida:
                    st.warning(f"⚠ Você está escolhendo um lote mais novo (data: {data_origem}). O lote mais antigo é {data_sugerida}.")
                    confirma_lote = st.checkbox("Tenho certeza que quero pegar este lote mais novo")
                    if not confirma_lote:
                        st.stop()

                destino = st.text_input("Endereço destino")
                qtd_mov = st.number_input("Quantidade a mover", min_value=1, value=1)

                if st.button("Confirmar Movimentação Interna", key="mov_interna"):
                    cursor.execute("SELECT quantidade FROM estoque WHERE codigo=? AND endereco=?", (str(codigo).strip(), origem))
                    qtd_atual = cursor.fetchone()[0]
                    if qtd_atual >= qtd_mov:
                        nova_qtd = qtd_atual - qtd_mov
                        if nova_qtd == 0:
                            cursor.execute("DELETE FROM estoque WHERE codigo=? AND endereco=?", (str(codigo).strip(), origem))
                        else:
                            cursor.execute("UPDATE estoque SET quantidade=? WHERE codigo=? AND endereco=?", (nova_qtd, str(codigo).strip(), origem))

                        cursor.execute("SELECT quantidade FROM estoque WHERE codigo=? AND endereco=?", (str(codigo).strip(), destino))
                        existe = cursor.fetchone()
                        if existe:
                            cursor.execute("UPDATE estoque SET quantidade=quantidade+? WHERE codigo=? AND endereco=?", (qtd_mov, str(codigo).strip(), destino))
                        else:
                            cursor.execute("INSERT INTO estoque (codigo, produto, endereco, quantidade, data_recebimento) VALUES (?,?,?,?,?)", 
                                           (str(codigo).strip(), produto, destino, qtd_mov, data_origem))

                        cursor.execute(
                            "INSERT INTO historico_movimentacao (data_hora,codigo,produto,origem,destino,quantidade) VALUES (?,?,?,?,?,?)",
                            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), str(codigo).strip(), produto, origem, destino, qtd_mov)
                        )
                        conn.commit()
                        st.success(f"{qtd_mov} unidade(s) de {produto} movidas de {origem} para {destino}")
                    else:
                        st.error("Quantidade insuficiente no endereço de origem")

            elif tipo_mov == "Saída (para pulmão/expedição)":
                endereco_origem = st.selectbox(
                    "Endereço de saída",
                    df_produto["endereco"].unique(),
                    index=df_produto["endereco"].tolist().index(endereco_sugerido)
                )

                data_origem = df_produto[df_produto['endereco'] == endereco_origem].iloc[0]['data_recebimento']
                if data_origem != data_sugerida:
                    st.warning(f"⚠ Você está escolhendo um lote mais novo (data: {data_origem}). O lote mais antigo é {data_sugerida}.")
                    confirma_lote = st.checkbox("Tenho certeza que quero pegar este lote mais novo")
                    if not confirma_lote:
                        st.stop()

                qtd_saida = st.number_input("Quantidade a retirar", min_value=1, value=1)
                destino_saida = "Pulmão/Expedição"

                if st.button("Confirmar Saída", key="mov_saida"):
                    cursor.execute("SELECT quantidade FROM estoque WHERE codigo=? AND endereco=?", (str(codigo).strip(), endereco_origem))
                    qtd_atual = cursor.fetchone()[0]
                    if qtd_atual >= qtd_saida:
                        nova_qtd = qtd_atual - qtd_saida
                        if nova_qtd == 0:
                            cursor.execute("DELETE FROM estoque WHERE codigo=? AND endereco=?", (str(codigo).strip(), endereco_origem))
                        else:
                            cursor.execute("UPDATE estoque SET quantidade=? WHERE codigo=? AND endereco=?", (nova_qtd, str(codigo).strip(), endereco_origem))
                        cursor.execute(
                            "INSERT INTO historico_movimentacao (data_hora,codigo,produto,origem,destino,quantidade) VALUES (?,?,?,?,?,?)",
                            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), str(codigo).strip(), produto, endereco_origem, destino_saida, qtd_saida)
                        )
                        conn.commit()
                        st.success(f"{qtd_saida} unidade(s) de {produto} retiradas do endereço {endereco_origem} para {destino_saida}")
                    else:
                        st.error("Quantidade insuficiente no endereço de origem")



# =========================
# HISTÓRICO
# =========================
if choice == "📜 Histórico":
  
    st.dataframe(listar_historico_recebimento(), use_container_width=True)
    st.subheader("Histórico de Movimentação")
    st.dataframe(listar_historico_movimentacao(), use_container_width=True)




# =========================
# USUÁRIOS
# -------------------------
elif choice == "👤 Usuários":
    
    
    # criar / alterar / excluir
    novo_usuario = st.text_input("Nome do usuário")
    nova_senha = st.text_input("Senha", type="password")
    nivel_usuario = st.selectbox("Nível do usuário", ["ADMIN", "OPERADOR"])
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Criar usuário"):
            if novo_usuario and nova_senha:
                try:
                    cursor.execute("INSERT INTO usuarios (usuario, senha, nivel) VALUES (?, ?, ?)", (novo_usuario.strip(), nova_senha.strip(), nivel_usuario))
                    conn.commit()
                    st.success(f"Usuário {novo_usuario} criado com sucesso!")
                except sqlite3.IntegrityError:
                    st.warning("Esse usuário já existe!")
            else:
                st.warning("Preencha usuário, senha e nível")
    with col2:
        if st.button("Alterar senha"):
            if novo_usuario and nova_senha:
                cursor.execute("UPDATE usuarios SET senha=?, nivel=? WHERE usuario=?", (nova_senha.strip(), nivel_usuario, novo_usuario.strip()))
                conn.commit()
                st.success(f"Senha e nível do usuário {novo_usuario} atualizados!")
            else:
                st.warning("Preencha usuário, nova senha e nível")
    with col3:
        if st.button("Excluir usuário"):
            if novo_usuario:
                cursor.execute("DELETE FROM usuarios WHERE usuario=?", (novo_usuario.strip(),))
                conn.commit()
                st.success(f"Usuário {novo_usuario} excluído!")
            else:
                st.warning("Preencha o nome do usuário para excluir")

    st.divider()
    st.subheader("Lista de Usuários")
    st.dataframe(listar_usuarios(), use_container_width=True)




# =========================
# FUNÇÃO DE SUGESTÃO INTELIGENTE
# =========================
def sugerir_enderecos_inteligente(df_corr, df_estoque, produto, qtd_paletes):

    df_corr = df_corr.copy()

    # Converte para numérico
    df_corr['andar'] = pd.to_numeric(df_corr['andar'], errors='coerce').fillna(0)
    df_corr['posicao'] = pd.to_numeric(df_corr['posicao'], errors='coerce').fillna(0)

    df_corr['endereco'] = df_corr['endereco'].astype(str).str.upper().str.strip()
    df_estoque['endereco'] = df_estoque['endereco'].astype(str).str.upper().str.strip()

    df_corr['ocupado'] = df_corr['endereco'].isin(df_estoque['endereco'])

    end_prod = df_estoque[df_estoque['produto'] == produto]['endereco'].unique()

    df_corr['score'] = 0
    df_corr.loc[df_corr['endereco'].isin(end_prod), 'score'] += 100
    df_corr.loc[df_corr['ocupado'] == False, 'score'] += 50
    df_corr['score'] += (10 - df_corr['andar'])
    df_corr['score'] += (10 - df_corr['posicao'])

    df_corr = df_corr.sort_values(by='score', ascending=False)

    return df_corr.head(qtd_paletes)

# =========================
# =========================
# ABA MAPA DE ENDEREÇOS
# =========================
if choice == "🗺️ Mapa de Endereços":

    st.subheader("🗺️ Mapa de Endereços Inteligente")

    # =========================
    # CARREGAR DADOS
    # =========================
    conn_end = sqlite3.connect("enderecos.db")
    df_enderecos = pd.read_sql(
        "SELECT corredor, coluna, andar, posicao, endereco FROM enderecos",
        conn_end
    )
    conn_end.close()

    df_estoque = listar_estoque()
    df_estoque = df_estoque[df_estoque["quantidade"] > 0]

    # =========================
    # NORMALIZAÇÃO
    # =========================
    df_enderecos['endereco'] = df_enderecos['endereco'].astype(str).str.upper().str.strip()
    df_estoque['endereco'] = df_estoque['endereco'].astype(str).str.upper().str.strip()

    df_enderecos[['andar','coluna','posicao']] = df_enderecos[['andar','coluna','posicao']].apply(
        pd.to_numeric, errors='coerce'
    ).fillna(0)

    if df_enderecos.empty:
        st.warning("⚠️ Não há endereços cadastrados no sistema")
    else:
        # =========================
        # MARCA OCUPAÇÃO
        # =========================
        df_enderecos['ocupado'] = df_enderecos['endereco'].isin(df_estoque['endereco'])
        df_enderecos = df_enderecos.sort_values(['corredor','andar','coluna','posicao'])

        # =========================
        # LISTA DE CORREDORES DINÂMICA (letras antes de números)
        # =========================
        def sort_key(c):
            c_str = str(c)  # converte para string
            return (c_str.isdigit(), c_str)

        corredores = sorted(df_enderecos['corredor'].unique(), key=sort_key)

        # =========================
        # TABS POR CORREDOR
        # =========================
        tabs = st.tabs([f"🏷️ Corredor {c}" for c in corredores])

        for i, corredor in enumerate(corredores):
            with tabs[i]:
                df_corr = df_enderecos[df_enderecos['corredor'] == corredor]

                total = len(df_corr)
                ocupados = df_corr['ocupado'].sum()
                livres = total - ocupados

                # =========================
                # KPIs VISUAL
                # =========================
                col1, col2, col3 = st.columns(3)
                col1.metric("Total", total, "📦")
                col2.metric("Ocupados", ocupados, "🟢")
                col3.metric("Livres", livres, "🔴")

                st.markdown("### 📋 Listagem de Endereços")
                # =========================
                # LISTAGEM OCUPADOS / LIVRES
                # =========================
                if col2.button(f"Ver Ocupados ({ocupados})", key=f"ocupados_{corredor}"):
                    df_ocupados = pd.merge(
                        df_corr[df_corr['ocupado']],
                        df_estoque,
                        on='endereco',
                        how='left'
                    )
                    st.markdown(f"### 🟢 Endereços Ocupados ({ocupados})")
                    cols = ['endereco','produto','quantidade']
                    if 'variacao' in df_estoque.columns:
                        cols.insert(2,'variacao')
                    st.dataframe(df_ocupados[cols], use_container_width=True)

                if col3.button(f"Ver Livres ({livres})", key=f"livres_{corredor}"):
                    df_livres = df_corr[~df_corr['ocupado']]
                    st.markdown(f"### 🔴 Endereços Livres ({livres})")
                    st.dataframe(df_livres[['endereco','andar','coluna','posicao']], use_container_width=True)

                st.divider()

                # =========================
                # SUGESTÃO INTELIGENTE
                # =========================
                st.markdown("### 🤖 Sugestão Inteligente de Endereçamento")
                produto_nome = st.text_input("Produto", key=f"prod_{corredor}")
                qtd_paletes = st.number_input(
                    "Qtd Paletes",
                    min_value=1,
                    step=1,
                    key=f"pal_{corredor}"
                )

                if st.button("Sugerir Endereços", key=f"sug_{corredor}"):
                    if not produto_nome:
                        st.warning("Informe o produto")
                    else:
                        sugestao = sugerir_enderecos_inteligente(df_corr, df_estoque, produto_nome, qtd_paletes)
                        st.success("📍 Melhores posições sugeridas:")
                        st.dataframe(
                            sugestao[['endereco','andar','coluna','posicao','score']],
                            use_container_width=True
                        )

                st.divider()             
 # =========================
# ABA CADASTRO DE PRODUTOS E ENDEREÇOS
# =========================
if choice == "📦 Cadastro":

    st.title("📦 Cadastro de Produtos e Endereços")

    import unidecode

  

    # ===== Cria tabela produtos =====
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT UNIQUE,
        descricao TEXT,
        codigo_barras TEXT
    )
    """)

    # ===== Cria tabela enderecos =====
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS enderecos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        corredor TEXT,
        coluna TEXT,
        andar TEXT,
        posicao TEXT,
        endereco TEXT
    )
    """)
    conn.commit()

    # ===== GARANTE COLUNAS ENDEREÇOS =====
    colunas_esperadas = ["corredor", "coluna", "andar", "posicao"]
    for col in colunas_esperadas:
        try:
            cursor.execute(f"ALTER TABLE enderecos ADD COLUMN {col} TEXT")
        except sqlite3.OperationalError:
            pass
    conn.commit()

    # ===== TABS DENTRO DO CADASTRO =====
    tab1, tab2 = st.tabs(["Produtos", "Endereços"])

    # =========================
    # TAB PRODUTOS
    # =========================
    with tab1:
        st.subheader("📦 Produtos")

        # --- Upload de planilha ---
        uploaded_file = st.file_uploader("Escolha a planilha de produtos (.xlsx ou .xls)", type=["xlsx","xls"], key="produtos")
        if uploaded_file:
            df = pd.read_excel(uploaded_file, dtype=str)
            df.columns = [unidecode.unidecode(c.strip().lower()) for c in df.columns]
            df = df[['codigo','descricao','codigo_barras']].drop_duplicates(subset=['codigo','codigo_barras'])
            st.dataframe(df, use_container_width=True)
            for _, row in df.iterrows():
                cursor.execute("""
                    INSERT OR IGNORE INTO produtos (codigo, descricao, codigo_barras)
                    VALUES (?, ?, ?)
                """, (row['codigo'], row['descricao'], row['codigo_barras']))
            conn.commit()

        # --- Cadastro manual ---
        st.markdown("### ➕ Adicionar Produto Manualmente")
        codigo = st.text_input("Código do Produto", key="manual_codigo")
        descricao = st.text_input("Descrição", key="manual_descricao")
        codigo_barras = st.text_input("Código de Barras", key="manual_cb")
        if st.button("Adicionar Produto Manual", key="btn_produto"):
            if codigo and descricao and codigo_barras:
                cursor.execute("""
                    INSERT OR IGNORE INTO produtos (codigo, descricao, codigo_barras)
                    VALUES (?, ?, ?)
                """, (codigo, descricao, codigo_barras))
                conn.commit()
                st.success("Produto adicionado!")
            else:
                st.error("Preencha todos os campos")

        # --- Lista produtos ---
        st.markdown("### 📋 Produtos Salvos")
        df_salvo = pd.read_sql("SELECT codigo, descricao, codigo_barras FROM produtos", conn)
        st.dataframe(df_salvo, use_container_width=True)



 # ABA ENDEREÇOS
    # =========================
    with tab2:
        st.subheader("🗺️ Endereços")

    import sqlite3
    import pandas as pd
    import re

    # --- Conexão com banco SQLite ---
    conn = sqlite3.connect("enderecos.db")
    c = conn.cursor()

    # Cria a tabela se não existir (sem coluna id)
    c.execute("""
    CREATE TABLE IF NOT EXISTS enderecos (
        corredor INTEGER,
        coluna INTEGER,
        andar INTEGER,
        posicao TEXT,
        endereco TEXT
    )
    """)
    conn.commit()

    # --- Upload de planilha ---
    uploaded_end_file = st.file_uploader(
        "Escolha a planilha de endereços (.xlsx ou .xls)", 
        type=["xlsx","xls"], 
        key="upload_enderecos"
    )

    if uploaded_end_file:
        df_enderecos = pd.read_excel(uploaded_end_file)

        # Renomeia colunas
        df_enderecos = df_enderecos.rename(columns={
            "Posição": "posicao",
            "Endereço": "endereco",
            "Corredor": "corredor",
            "Coluna": "coluna",
            "Andar": "andar"
        })

        # Função para extrair corredor, coluna, andar e posição
        def parse_endereco(end):
            if pd.isna(end):
                return pd.Series([0,0,0,""])
            corredor = re.search(r'CR(\d+)', end)
            coluna = re.search(r'CL(\d+)', end)
            andar = re.search(r'V(\d+)', end)
            posicao = re.search(r'([DE])$', end)
            return pd.Series([
                int(corredor.group(1)) if corredor else 0,
                int(coluna.group(1)) if coluna else 0,
                int(andar.group(1)) if andar else 0,
                posicao.group(1) if posicao else ""
            ])

        # Extrai valores
        df_enderecos[["corredor","coluna","andar","posicao"]] = df_enderecos["endereco"].apply(parse_endereco)

        # Preenche valores faltantes
        for col in ["corredor","coluna","andar","endereco"]:
            df_enderecos[col] = df_enderecos[col].fillna(0)

        # Mostra planilha carregada
        st.markdown("### 📌 Endereços Carregados")
        st.dataframe(df_enderecos, use_container_width=True)

        # Botão para adicionar ao banco
        if st.button("💾 Adicionar ao Sistema"):
            df_salvo = pd.read_sql("SELECT corredor, coluna, andar, posicao, endereco FROM enderecos", conn)
            df_novos = df_enderecos[~df_enderecos['endereco'].isin(df_salvo['endereco'])]
            df_novos.to_sql("enderecos", conn, if_exists="append", index=False)
            st.success(f"✅ {len(df_novos)} endereços adicionados com sucesso!")

    # Mostra todos os endereços salvos (sem id)
    df_salvo = pd.read_sql("SELECT corredor, coluna, andar, posicao, endereco FROM enderecos", conn)
    st.markdown("### 📂 Endereços Salvos")
    st.dataframe(df_salvo, use_container_width=True)
