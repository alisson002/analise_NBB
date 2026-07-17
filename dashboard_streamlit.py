"""
Dashboard NBB - Analise de Dados do Novo Basquete Brasil (2008-2022)
Portfolio de Data Science
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACAO DA PAGINA
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard NBB - Novo Basquete Brasil",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CSS CUSTOMIZADO
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Fundo geral */
    .stApp {
        background-color: #0E1117;
    }

    /* Cards de KPI */
    .kpi-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #FF6B35;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(255, 107, 53, 0.15);
        transition: transform 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255, 107, 53, 0.25);
    }
    .kpi-value {
        font-size: 2.4rem;
        font-weight: 800;
        color: #FF6B35;
        margin: 0;
        line-height: 1.2;
    }
    .kpi-label {
        font-size: 0.95rem;
        color: #a0a0a0;
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Card de info / destaque */
    .info-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #0f3460 100%);
        border-left: 4px solid #FF6B35;
        border-radius: 8px;
        padding: 18px 22px;
        margin-bottom: 12px;
    }
    .info-card h3 {
        color: #FF6B35;
        margin: 0 0 6px 0;
        font-size: 1.1rem;
    }
    .info-card p {
        color: #e0e0e0;
        margin: 0;
        font-size: 0.95rem;
    }
    .info-card .big-number {
        font-size: 2rem;
        font-weight: 700;
        color: #FFD700;
    }

    /* Titulo da sidebar */
    .sidebar-title {
        color: #FF6B35;
        font-size: 1.5rem;
        font-weight: 700;
        text-align: center;
        padding: 10px 0 20px 0;
        border-bottom: 2px solid #FF6B35;
        margin-bottom: 20px;
    }

    /* Section headers */
    .section-header {
        color: #FF6B35;
        font-size: 1.6rem;
        font-weight: 700;
        margin: 30px 0 15px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid rgba(255, 107, 53, 0.3);
    }

    /* Tabelas estilizadas */
    .styled-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
    }
    .styled-table th {
        background: #FF6B35;
        color: white;
        padding: 10px 12px;
        text-align: left;
    }
    .styled-table td {
        padding: 8px 12px;
        border-bottom: 1px solid #2a2a3e;
        color: #e0e0e0;
    }
    .styled-table tr:hover td {
        background: rgba(255, 107, 53, 0.08);
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #666;
        padding: 30px 0 10px 0;
        font-size: 0.85rem;
        border-top: 1px solid #2a2a3e;
        margin-top: 50px;
    }

    /* Ajuste sidebar radio */
    .stRadio > div {
        gap: 2px;
    }

    /* Divider */
    .custom-divider {
        border: none;
        height: 1px;
        background: linear-gradient(to right, transparent, #FF6B35, transparent);
        margin: 25px 0;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PALETA DE CORES
# ─────────────────────────────────────────────────────────────────────────────
COLORS = ['#FF6B35', '#FFA07A', '#FFD700', '#4ECDC4', '#45B7D1',
          '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F']
BG_TRANSPARENT = 'rgba(0,0,0,0)'


# ─────────────────────────────────────────────────────────────────────────────
# CARREGAMENTO DOS DADOS
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    """Carrega os datasets do NBB."""
    try:
        df = pd.read_csv('Base_NBB.csv', encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv('Base_NBB.csv', encoding='latin-1')

    try:
        df_class = pd.read_csv('Classificao.csv', sep=';', encoding='utf-8')
    except UnicodeDecodeError:
        df_class = pd.read_csv('Classificao.csv', sep=';', encoding='latin-1')

    # Limpar BOM se existir
    df.columns = [c.strip().replace('\ufeff', '') for c in df.columns]
    df_class.columns = [c.strip().replace('\ufeff', '') for c in df_class.columns]

    # Limpeza (ver README — "Limitacoes conhecidas dos dados"):
    # 1) remove 6 linhas invalidas (Jogador '#', uma delas com Equipe '0')
    df = df[df['Jogador'] != '#'].reset_index(drop=True)
    # 2) descarta colunas 100% duplicadas de PTS_TOTAL / PTS_PORJOGO
    df = df.drop(columns=[c for c in ('Pts_TOTAL', 'Pts_PORJOGO') if c in df.columns])

    return df, df_class


df, df_class = load_data()


# ─────────────────────────────────────────────────────────────────────────────
# FUNCOES AUXILIARES DE LAYOUT
# ─────────────────────────────────────────────────────────────────────────────
def kpi_card(value, label):
    """Retorna HTML de um card KPI."""
    return f"""
    <div class="kpi-card">
        <p class="kpi-value">{value}</p>
        <p class="kpi-label">{label}</p>
    </div>
    """


def info_card(title, content, big_number=None):
    """Retorna HTML de um card informativo."""
    num_html = f'<span class="big-number">{big_number}</span><br>' if big_number else ''
    return f"""
    <div class="info-card">
        <h3>{title}</h3>
        <p>{num_html}{content}</p>
    </div>
    """


def section_header(text):
    """Retorna HTML de um cabecalho de secao."""
    st.markdown(f'<div class="section-header">{text}</div>', unsafe_allow_html=True)


def divider():
    """Linha divisoria decorativa."""
    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)


def apply_chart_layout(fig, title="", height=500, showlegend=True):
    """Aplica layout padrao aos graficos Plotly."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#e0e0e0'), x=0.5, xanchor='center'),
        plot_bgcolor=BG_TRANSPARENT,
        paper_bgcolor=BG_TRANSPARENT,
        font=dict(color='#a0a0a0', size=12),
        height=height,
        showlegend=showlegend,
        template='plotly_dark',
        margin=dict(l=60, r=30, t=60, b=50),
        hoverlabel=dict(bgcolor='#1a1a2e', font_size=13, font_color='#e0e0e0'),
    )
    fig.update_xaxes(gridcolor='rgba(255,255,255,0.05)', zeroline=False)
    fig.update_yaxes(gridcolor='rgba(255,255,255,0.05)', zeroline=False)
    return fig


def df_to_html_table(dataframe, max_rows=None):
    """Converte um DataFrame em tabela HTML estilizada."""
    if max_rows:
        dataframe = dataframe.head(max_rows)
    header = ''.join(f'<th>{c}</th>' for c in dataframe.columns)
    rows = ''
    for _, row in dataframe.iterrows():
        cells = ''.join(f'<td>{v}</td>' for v in row.values)
        rows += f'<tr>{cells}</tr>'
    return f'<table class="styled-table"><thead><tr>{header}</tr></thead><tbody>{rows}</tbody></table>'


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR / NAVEGACAO
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">🏀 Dashboard NBB</div>', unsafe_allow_html=True)
    page = st.radio(
        "Navegacao",
        [
            "🏠 Visao Geral",
            "🏆 Ranking de Jogadores",
            "📊 Analise Tatica",
            "👥 Analise de Times",
            "📈 Consistencia e Evolucao",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align:center; color:#666; font-size:0.8rem; padding:10px;">
            <strong>Dados:</strong> 14 temporadas<br>
            2008-09 a 2021-22<br><br>
            <strong>Fonte:</strong> NBB / Kaggle
        </div>
        """,
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# PAGINA: VISAO GERAL
# ═══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Visao Geral":
    st.markdown("# 🏀 Novo Basquete Brasil — Visao Geral")
    st.markdown(
        "*Panorama completo de 14 temporadas do principal campeonato de basquete do Brasil (2008-09 a 2021-22).*"
    )
    divider()

    # ── KPIs ──
    n_temporadas = df['Temporada'].nunique()
    n_jogadores = df['Jogador'].nunique()
    n_equipes = df['Equipe'].nunique()
    n_registros = len(df)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card(n_temporadas, "Total de Temporadas"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card(f"{n_jogadores:,}".replace(",", "."), "Nomes de Jogadores"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card(n_equipes, "Equipes"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card(f"{n_registros:,}".replace(",", "."), "Registros Validos"), unsafe_allow_html=True)

    st.caption(
        "⚠️ A base identifica atletas apenas pelo primeiro nome/apelido — nomes comuns (Alex, Jefferson, Arthur, "
        "Mineiro) agregam mais de um jogador; contagens e rankings por jogador sao 'por nome'. "
        "Os registros ja excluem 6 linhas invalidas (Jogador = '#')."
    )

    divider()

    # ── Titulos por Equipe ──
    col_left, col_right = st.columns(2)

    with col_left:
        section_header("🏆 Titulos por Equipe")
        campeoes = df_class[df_class['Classificação'] == 1]['Equipe'].value_counts().reset_index()
        campeoes.columns = ['Equipe', 'Titulos']
        campeoes = campeoes.sort_values('Titulos', ascending=True)

        fig_titulos = px.bar(
            campeoes, x='Titulos', y='Equipe', orientation='h',
            color_discrete_sequence=['#FF6B35'],
            text='Titulos',
        )
        fig_titulos.update_traces(textposition='outside', textfont=dict(color='#e0e0e0', size=14))
        fig_titulos.update_coloraxes(showscale=False)
        apply_chart_layout(fig_titulos, "Campeonatos Conquistados no NBB", height=400, showlegend=False)
        st.plotly_chart(fig_titulos, use_container_width=True)

    # ── MVPs por Equipe (Q14 parcial) ──
    with col_right:
        section_header("🌟 MVPs por Equipe (Q14)")
        mvps_equipe = (
            df[df['MVP'] == 1.0]
            .groupby('Equipe')
            .agg(total_mvps=('MVP', 'count'))
            .sort_values('total_mvps', ascending=True)
            .reset_index()
        )
        fig_mvps = px.bar(
            mvps_equipe, x='total_mvps', y='Equipe', orientation='h',
            color_discrete_sequence=['#FF6B35'],
            text='total_mvps',
        )
        fig_mvps.update_traces(textposition='outside', textfont=dict(color='#e0e0e0', size=14))
        fig_mvps.update_coloraxes(showscale=False)
        apply_chart_layout(fig_mvps, "Premios MVP por Equipe", height=400, showlegend=False)
        st.plotly_chart(fig_mvps, use_container_width=True)

    divider()

    # ── Nivel Tecnico da Liga (Q13 - grafico de linha) ──
    section_header("📈 Nivel Tecnico da Liga por Temporada (Q13)")
    st.markdown("*Indice composto baseado na eficiencia, pontuacao e aproveitamento de 2 e 3 pontos — soma dos componentes normalizados (escala 0–4), como no notebook.*")

    filtro_tecnico = df[df['JO_TOTAL'] >= 15]
    nivel_tecnico = (
        filtro_tecnico.groupby('Temporada')
        .agg(
            media_ef=('EF_PORJOGO', 'mean'),
            media_pts=('PTS_PORJOGO', 'mean'),
            media_2p_pct=('2P%_PORJOGO', 'mean'),
            media_3p_pct=('3P%_PORJOGO', 'mean'),
        )
    )
    for col in ['media_ef', 'media_pts', 'media_2p_pct', 'media_3p_pct']:
        rng = nivel_tecnico[col].max() - nivel_tecnico[col].min()
        if rng == 0:
            nivel_tecnico[f'{col}_norm'] = 0
        else:
            nivel_tecnico[f'{col}_norm'] = (nivel_tecnico[col] - nivel_tecnico[col].min()) / rng

    nivel_tecnico['indice_qualidade'] = (
        nivel_tecnico['media_ef_norm'] + nivel_tecnico['media_pts_norm'] +
        nivel_tecnico['media_2p_pct_norm'] + nivel_tecnico['media_3p_pct_norm']
    ).round(3)

    nt = nivel_tecnico.reset_index()

    fig_nt = go.Figure()
    fig_nt.add_trace(go.Scatter(
        x=nt['Temporada'], y=nt['indice_qualidade'],
        mode='lines+markers',
        name='Indice de Qualidade',
        line=dict(color='#FF6B35', width=3),
        marker=dict(size=10, color='#FF6B35', line=dict(width=2, color='#FFD700')),
        hovertemplate='<b>%{x}</b><br>Indice: %{y:.3f}<extra></extra>',
    ))
    fig_nt.add_trace(go.Scatter(
        x=nt['Temporada'], y=nt['indice_qualidade'],
        mode='none',
        fill='tozeroy',
        fillcolor='rgba(255, 107, 53, 0.1)',
        showlegend=False,
        hoverinfo='skip',
    ))
    apply_chart_layout(fig_nt, "Indice de Qualidade Tecnica da Liga", height=420, showlegend=False)
    fig_nt.update_xaxes(type='category', categoryorder='array', categoryarray=nt['Temporada'].tolist(), tickangle=-45)
    st.plotly_chart(fig_nt, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGINA: RANKING DE JOGADORES
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🏆 Ranking de Jogadores":
    st.markdown("# 🏆 Ranking de Jogadores")
    st.markdown("*Os maiores nomes da historia do NBB em numeros.*")
    divider()

    # ── Q1: Top 10 Pontuadores Historicos ──
    section_header("🔥 Top 10 Pontuadores Historicos (Q1)")
    st.markdown("*Soma de `PTS_TOTAL` ao longo de todas as temporadas.*")

    top_pontuadores = (
        df.groupby('Jogador')['PTS_TOTAL']
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
        .rename(columns={'PTS_TOTAL': 'Pontos_Acumulados'})
    )
    top_pontuadores = top_pontuadores.sort_values('Pontos_Acumulados', ascending=True)

    fig_q1 = px.bar(
        top_pontuadores, x='Pontos_Acumulados', y='Jogador', orientation='h',
        color_discrete_sequence=['#FF6B35'],
        text='Pontos_Acumulados',
    )
    fig_q1.update_traces(
        texttemplate='%{text:,.0f}', textposition='outside',
        textfont=dict(color='#e0e0e0', size=13),
    )
    fig_q1.update_coloraxes(showscale=False)
    apply_chart_layout(fig_q1, "Top 10 Maiores Pontuadores da Historia do NBB (por nome)", height=480, showlegend=False)
    st.plotly_chart(fig_q1, use_container_width=True)

    st.markdown(info_card(
        "⚠️ Limitacao dos dados",
        "A coluna <strong>Jogador</strong> traz apenas o primeiro nome/apelido. Os nomes <strong>Alex, Jefferson, "
        "Arthur e Mineiro</strong> comprovadamente agregam mais de um atleta (equipes diferentes na mesma temporada). "
        "Leia este ranking como <strong>pontos acumulados por nome</strong>.",
    ), unsafe_allow_html=True)

    divider()

    # ── Q2: Recordes de DD e TD ──
    section_header("📋 Recordes de Duplos-Duplos e Triplos-Duplos (Q2)")

    # Recordes incluem todos os empatados no valor maximo (o recorde de TD e do
    # mesmo Georginho em duas temporadas: 2019-20 e 2020-21)
    dd_records = df[df['DD_TOTAL'] == df['DD_TOTAL'].max()]
    td_records = df[df['TD_TOTAL'] == df['TD_TOTAL'].max()]

    def _record_info(rows):
        nomes = ' / '.join(dict.fromkeys(rows['Jogador']))
        detalhe = '<br>'.join(f"{r['Equipe']} — {r['Temporada']}" for _, r in rows.iterrows())
        return nomes, detalhe

    col_dd, col_td = st.columns(2)
    with col_dd:
        nomes_dd, det_dd = _record_info(dd_records)
        st.markdown(info_card(
            "🥇 Recorde de Duplos-Duplos em uma Temporada",
            f"<strong>{nomes_dd}</strong><br>{det_dd}",
            big_number=f"{int(dd_records['DD_TOTAL'].iloc[0])} DD",
        ), unsafe_allow_html=True)
    with col_td:
        nomes_td, det_td = _record_info(td_records)
        st.markdown(info_card(
            "🥇 Recorde de Triplos-Duplos em uma Temporada",
            f"<strong>{nomes_td}</strong><br>{det_td}",
            big_number=f"{int(td_records['TD_TOTAL'].iloc[0])} TD",
        ), unsafe_allow_html=True)

    divider()

    # ── Q3: Top 5 Assistentes por Jogo ──
    section_header("🎯 Top 5 Assistentes por Jogo (Q3)")
    st.markdown("*Minimo de 20 jogos na temporada.*")

    top_assistentes = (
        df[df['JO_TOTAL'] >= 20]
        .nlargest(5, 'AS_PORJOGO')
        [['Jogador', 'Equipe', 'Temporada', 'AS_PORJOGO', 'JO_TOTAL']]
        .reset_index(drop=True)
    )
    top_assistentes.index = range(1, len(top_assistentes) + 1)

    col_tbl, col_chart = st.columns([1, 1.2])

    with col_tbl:
        display_ast = top_assistentes.copy()
        display_ast.columns = ['Jogador', 'Equipe', 'Temporada', 'Assist/Jogo', 'Jogos']
        st.markdown(df_to_html_table(display_ast), unsafe_allow_html=True)

    with col_chart:
        ast_chart = top_assistentes.sort_values('AS_PORJOGO', ascending=True)
        fig_q3 = px.bar(
            ast_chart, x='AS_PORJOGO', y='Jogador', orientation='h',
            color_discrete_sequence=['#FF6B35'],
            text=ast_chart['AS_PORJOGO'].apply(lambda x: f"{x:.2f}"),
            hover_data=['Equipe', 'Temporada', 'JO_TOTAL'],
        )
        fig_q3.update_traces(textposition='outside', textfont=dict(color='#e0e0e0', size=13))
        fig_q3.update_coloraxes(showscale=False)
        apply_chart_layout(fig_q3, "Media de Assistencias por Jogo", height=350, showlegend=False)
        st.plotly_chart(fig_q3, use_container_width=True)

    divider()

    # ── Q5: MVPs e suas estatisticas ──
    section_header("🌟 MVPs do NBB — Todas as Temporadas (Q5)")

    mvps_all = df[df['MVP'] == 1.0][
        ['Jogador', 'Equipe', 'Temporada', 'PTS_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO', 'EF_PORJOGO', 'JO_TOTAL']
    ].sort_values('Temporada', ascending=False).reset_index(drop=True)
    mvps_all.index = range(1, len(mvps_all) + 1)

    display_mvps = mvps_all.copy()
    display_mvps.columns = ['Jogador', 'Equipe', 'Temporada', 'Pts/Jogo', 'Reb/Jogo', 'Ast/Jogo', 'Efic/Jogo', 'Jogos']
    st.markdown(df_to_html_table(display_mvps), unsafe_allow_html=True)

    st.markdown("")

    # Jogadores com multiplos MVPs
    mvp_multi = (
        df[df['MVP'] == 1.0]
        .groupby('Jogador')
        .agg(total_mvps=('MVP', 'count'), temporadas=('Temporada', lambda x: ', '.join(sorted(x))))
        .query('total_mvps > 1')
        .sort_values('total_mvps', ascending=False)
        .reset_index()
    )
    if len(mvp_multi) > 0:
        for _, row in mvp_multi.iterrows():
            st.markdown(info_card(
                f"⭐ {row['Jogador']} — {row['total_mvps']}x MVP",
                f"Temporadas: {row['temporadas']}",
            ), unsafe_allow_html=True)

    divider()

    # ── Q15: Top 10 Indice de Dominancia ──
    section_header("💪 Top 10 Indice de Dominancia (Q15)")
    st.markdown("*Z-scores de pontos, rebotes, assistencias e eficiencia por jogo, normalizados dentro de cada temporada.*")

    df_dom = df[df['JO_TOTAL'] >= 20].copy()
    for col in ['PTS_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO', 'EF_PORJOGO']:
        media = df_dom.groupby('Temporada')[col].transform('mean')
        std = df_dom.groupby('Temporada')[col].transform('std')
        df_dom[f'z_{col}'] = (df_dom[col] - media) / std

    df_dom['Indice_Dominancia'] = (
        df_dom['z_PTS_PORJOGO'] + df_dom['z_RT_PORJOGO'] +
        df_dom['z_AS_PORJOGO'] + df_dom['z_EF_PORJOGO']
    ).round(3)

    top_dom = (
        df_dom.sort_values(['Indice_Dominancia', 'Jogador', 'Temporada'], ascending=[False, True, True]).head(10)
        [['Jogador', 'Equipe', 'Temporada', 'PTS_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO', 'EF_PORJOGO', 'Indice_Dominancia']]
        .reset_index(drop=True)
    )
    top_dom_chart = top_dom.sort_values('Indice_Dominancia', ascending=True)

    fig_q15 = px.bar(
        top_dom_chart,
        x='Indice_Dominancia',
        y=top_dom_chart.apply(lambda r: f"{r['Jogador']} ({r['Temporada']})", axis=1),
        orientation='h',
        color_discrete_sequence=['#FF6B35'],
        text=top_dom_chart['Indice_Dominancia'].apply(lambda x: f"{x:.3f}"),
        hover_data={
            'Indice_Dominancia': False,
        },
        custom_data=['Jogador', 'Equipe', 'Temporada', 'PTS_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO', 'EF_PORJOGO'],
    )
    fig_q15.update_traces(
        textposition='outside', textfont=dict(color='#e0e0e0', size=12),
        hovertemplate=(
            '<b>%{customdata[0]}</b> — %{customdata[1]}<br>'
            'Temporada: %{customdata[2]}<br>'
            'Pts/Jogo: %{customdata[3]:.2f} | Reb/Jogo: %{customdata[4]:.2f}<br>'
            'Ast/Jogo: %{customdata[5]:.2f} | Efic/Jogo: %{customdata[6]:.2f}<br>'
            '<b>Indice: %{x:.3f}</b><extra></extra>'
        ),
    )
    fig_q15.update_coloraxes(showscale=False)
    fig_q15.update_layout(yaxis_title='')
    apply_chart_layout(fig_q15, "Top 10 Performances Mais Dominantes da Historia do NBB", height=500, showlegend=False)
    st.plotly_chart(fig_q15, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGINA: ANALISE TATICA
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Analise Tatica":
    st.markdown("# 📊 Analise Tatica")
    st.markdown("*Tendencias ofensivas, defensivas e correlacoes estatisticas.*")
    divider()

    # ── Q4: Evolucao dos 3 pontos ──
    section_header("🎯 Evolucao dos Arremessos de 3 Pontos (Q4)")
    st.markdown("*Media de tentativas e aproveitamento de 3 pontos por temporada (min. 10 jogos).*")

    filtro_3p = df[df['JO_TOTAL'] >= 10]
    evolucao_3p = (
        filtro_3p.groupby('Temporada')
        .agg(
            media_3pt_tentados=('3PT_PORJOGO', 'mean'),
            media_aproveitamento_3p=('3P%_PORJOGO', 'mean'),
        )
        .round(2)
        .reset_index()
    )

    col_q4a, col_q4b = st.columns(2)

    with col_q4a:
        fig_q4a = go.Figure(go.Bar(
            x=evolucao_3p['Temporada'], y=evolucao_3p['media_3pt_tentados'],
            marker_color='#FF6B35',
            hovertemplate='<b>%{x}</b><br>Tentativas: %{y:.2f}<extra></extra>',
        ))
        apply_chart_layout(fig_q4a, "Tentativas de 3 Pontos por Jogo", height=420, showlegend=False)
        fig_q4a.update_xaxes(tickangle=-45)
        fig_q4a.update_yaxes(title_text='Tentativas por jogo', rangemode='tozero')
        st.plotly_chart(fig_q4a, use_container_width=True)

    with col_q4b:
        fig_q4b = go.Figure(go.Scatter(
            x=evolucao_3p['Temporada'], y=evolucao_3p['media_aproveitamento_3p'],
            mode='lines+markers', line=dict(color='#4ECDC4', width=3), marker=dict(size=8, color='#4ECDC4'),
            hovertemplate='<b>%{x}</b><br>Aproveitamento: %{y:.2f}%<extra></extra>',
        ))
        apply_chart_layout(fig_q4b, "Aproveitamento de 3 Pontos (%)", height=420, showlegend=False)
        fig_q4b.update_xaxes(tickangle=-45)
        fig_q4b.update_yaxes(title_text='Aproveitamento (%)')
        st.plotly_chart(fig_q4b, use_container_width=True)

    st.caption(
        f"Tentativas por jogo subiram de {evolucao_3p['media_3pt_tentados'].iloc[0]:.2f} (2008-09) para "
        f"{evolucao_3p['media_3pt_tentados'].iloc[-1]:.2f} (2021-22) — alta de "
        f"{(evolucao_3p['media_3pt_tentados'].iloc[-1] / evolucao_3p['media_3pt_tentados'].iloc[0] - 1) * 100:.0f}% — "
        f"enquanto o aproveitamento seguiu estavel, em torno de {evolucao_3p['media_aproveitamento_3p'].mean():.0f}%."
    )

    divider()

    # ── Q6: Correlacao EF vs Pts ──
    section_header("📉 Correlacao: Eficiencia vs Pontuacao (Q6)")

    filtro_jogos = df[df['JO_TOTAL'] >= 15].copy()
    correlacao_ef_pts = filtro_jogos['EF_PORJOGO'].corr(filtro_jogos['PTS_PORJOGO'])

    col_corr_info, col_corr_chart = st.columns([1, 2.5])
    with col_corr_info:
        st.markdown(info_card(
            "Correlacao de Pearson",
            f"Eficiencia por jogo vs Pontos por jogo.<br><br>"
            f"Uma correlacao de <strong>{correlacao_ef_pts:.2f}</strong> indica que pontuacao e o principal "
            f"componente da eficiencia, mas nao o unico.",
            big_number=f"{correlacao_ef_pts:.4f}",
        ), unsafe_allow_html=True)

        # Jogadores de impacto silencioso
        mediana_ef = filtro_jogos['EF_PORJOGO'].median()
        mediana_pts = filtro_jogos['PTS_PORJOGO'].median()
        silenciosos = filtro_jogos[
            (filtro_jogos['EF_PORJOGO'] > mediana_ef * 1.5) &
            (filtro_jogos['PTS_PORJOGO'] < mediana_pts)
        ].nlargest(3, 'EF_PORJOGO')[['Jogador', 'Equipe', 'Temporada', 'EF_PORJOGO', 'PTS_PORJOGO']]

        if len(silenciosos) > 0:
            st.markdown(info_card(
                "🤫 Impacto Silencioso",
                "Jogadores com alta eficiencia e baixa pontuacao — contribuem com rebotes, assistencias e defesa.",
            ), unsafe_allow_html=True)

    with col_corr_chart:
        fig_q6 = px.scatter(
            filtro_jogos, x='PTS_PORJOGO', y='EF_PORJOGO',
            color_discrete_sequence=['#FF6B35'],
            opacity=0.5,
            labels={'PTS_PORJOGO': 'Pontos por Jogo', 'EF_PORJOGO': 'Eficiencia por Jogo'},
            hover_data=['Jogador', 'Equipe', 'Temporada'],
        )
        fig_q6.update_traces(
            marker=dict(size=5, line=dict(width=0)),
            selector=dict(mode='markers'),
        )
        # Trendline manual com numpy (sem statsmodels)
        x_vals = filtro_jogos['PTS_PORJOGO'].dropna().values
        y_vals = filtro_jogos.loc[filtro_jogos['PTS_PORJOGO'].notna(), 'EF_PORJOGO'].values
        mask = ~np.isnan(x_vals) & ~np.isnan(y_vals)
        coeffs = np.polyfit(x_vals[mask], y_vals[mask], 1)
        x_line = np.linspace(x_vals[mask].min(), x_vals[mask].max(), 100)
        y_line = np.polyval(coeffs, x_line)
        fig_q6.add_trace(go.Scatter(x=x_line, y=y_line, mode='lines', line=dict(color='#FFD700', width=2, dash='dash'), showlegend=False))
        apply_chart_layout(fig_q6, f"EF/Jogo vs Pts/Jogo (r = {correlacao_ef_pts:.4f})", height=500, showlegend=False)
        st.plotly_chart(fig_q6, use_container_width=True)

    divider()

    # ── Q7: Top 10 BR/ER Ratio ──
    section_header("🛡️ Top 10 Relacao Bolas Recuperadas / Erros (Q7)")
    st.markdown("*Minimo de 15 jogos e pelo menos 1 erro. Mede a 'limpeza' defensiva.*")

    df_bre = df[(df['JO_TOTAL'] >= 15) & (df['ER_TOTAL'] > 0)].copy()
    df_bre['BR_ER_ratio'] = (df_bre['BR_TOTAL'] / df_bre['ER_TOTAL']).round(2)

    top_br_er = (
        df_bre.sort_values(['BR_ER_ratio', 'BR_TOTAL', 'Jogador'], ascending=[False, False, True]).head(10)
        [['Jogador', 'Equipe', 'Temporada', 'BR_TOTAL', 'ER_TOTAL', 'BR_ER_ratio', 'JO_TOTAL']]
        .reset_index(drop=True)
    )

    top_br_chart = top_br_er.sort_values('BR_ER_ratio', ascending=True)

    fig_q7 = px.bar(
        top_br_chart,
        x='BR_ER_ratio',
        y=top_br_chart.apply(lambda r: f"{r['Jogador']} ({r['Temporada']})", axis=1),
        orientation='h',
        color_discrete_sequence=['#FF6B35'],
        text=top_br_chart['BR_ER_ratio'].apply(lambda x: f"{x:.2f}"),
        hover_data=['Equipe', 'BR_TOTAL', 'ER_TOTAL', 'JO_TOTAL'],
    )
    fig_q7.update_traces(textposition='outside', textfont=dict(color='#e0e0e0', size=12))
    fig_q7.update_coloraxes(showscale=False)
    fig_q7.update_layout(yaxis_title='')
    apply_chart_layout(fig_q7, "Melhor Relacao BR/ER — Defensores Mais Inteligentes", height=480, showlegend=False)
    st.plotly_chart(fig_q7, use_container_width=True)

    st.caption(
        f"Desempate: razao, depois total de bolas recuperadas e nome. A mediana da liga e "
        f"{df_bre['BR_ER_ratio'].median():.2f} — a maioria dos jogadores comete mais erros do que recupera bolas; "
        "razoes acima de 1 ja indicam defesa limpa."
    )

    divider()

    # ── Q10: Top 4 vs Demais — Bolas Recuperadas ──
    section_header("⚔️ Top 4 vs Demais Times — Bolas Recuperadas (Q10)")
    st.markdown("*Comparacao da media de bolas recuperadas por equipe entre os 4 primeiros e os demais.*")

    br_por_time = (
        df.groupby(['Equipe', 'Temporada'])['BR_TOTAL']
        .sum()
        .reset_index()
        .rename(columns={'BR_TOTAL': 'BR_Total_Equipe'})
    )
    merge_br = br_por_time.merge(df_class, on=['Equipe', 'Temporada'], how='inner')
    merge_br['Top4'] = merge_br['Classificação'] <= 4

    comparacao = merge_br.groupby('Top4')['BR_Total_Equipe'].mean().round(2)
    media_top4 = comparacao.get(True, 0)
    media_demais = comparacao.get(False, 0)
    diferenca = media_top4 - media_demais

    col_bar, col_info = st.columns([1.5, 1])

    with col_bar:
        df_comp = pd.DataFrame({
            'Grupo': ['Top 4', 'Demais Times'],
            'Media_BR': [media_top4, media_demais],
        })
        fig_q10 = px.bar(
            df_comp, x='Grupo', y='Media_BR',
            color='Grupo',
            color_discrete_map={'Top 4': '#FF6B35', 'Demais Times': '#45B7D1'},
            text=df_comp['Media_BR'].apply(lambda x: f"{x:.2f}"),
        )
        fig_q10.update_traces(textposition='outside', textfont=dict(color='#e0e0e0', size=16))
        apply_chart_layout(fig_q10, "Media de Bolas Recuperadas por Equipe", height=420, showlegend=False)
        fig_q10.update_layout(xaxis_title='', yaxis_title='Media de BR Total por Equipe')
        st.plotly_chart(fig_q10, use_container_width=True)

    with col_info:
        st.markdown(info_card(
            "📊 Comparacao Top 4 vs Demais",
            f"<strong>Top 4:</strong> {media_top4:.2f} BR/equipe<br>"
            f"<strong>Demais:</strong> {media_demais:.2f} BR/equipe<br>"
            f"<strong>Diferenca:</strong> {diferenca:.2f} "
            f"({(media_top4 / media_demais - 1) * 100:+.1f}%)<br><br>"
            "O dado <strong>refuta a hipotese</strong>: os times do Top 4 recuperam ate <em>menos</em> bolas "
            "que os demais. Roubo de bola, isoladamente, nao e o diferencial competitivo dos melhores times.",
        ), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGINA: ANALISE DE TIMES
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "👥 Analise de Times":
    st.markdown("# 👥 Analise de Times")
    st.markdown("*Relacao entre desempenho individual e sucesso coletivo.*")
    divider()

    # ── Q8: Jogador mais eficiente vs Campeao ──
    section_header("🏅 Jogador Mais Eficiente vs Time Campeao (Q8)")
    st.markdown("*O jogador mais eficiente da temporada (eficiencia por jogo, min. 15 jogos) jogava no time campeao?*")

    mais_eficiente = (
        df[df['JO_TOTAL'] >= 15]
        .sort_values(['Temporada', 'EF_PORJOGO'], ascending=[True, False])
        .groupby('Temporada')
        .first()
        .reset_index()
        [['Jogador', 'Equipe', 'Temporada', 'EF_PORJOGO']]
    )
    campeoes_temp = (
        df_class[df_class['Classificação'] == 1][['Equipe', 'Temporada']]
        .rename(columns={'Equipe': 'Equipe_Campea'})
    )
    comp = mais_eficiente.merge(campeoes_temp, on='Temporada', how='left')
    comp['No_Campeao'] = comp['Equipe'] == comp['Equipe_Campea']
    total_match = comp['No_Campeao'].sum()
    total_seasons = len(comp)

    st.markdown(info_card(
        "🔍 Resultado",
        f"O jogador mais eficiente estava no campeao em <strong>{total_match} de {total_seasons}</strong> temporadas. "
        "Basquete e fundamentalmente um esporte <strong>coletivo</strong>.",
    ), unsafe_allow_html=True)

    # Tabela com cores
    comp_display = comp[['Jogador', 'Equipe', 'Temporada', 'EF_PORJOGO', 'Equipe_Campea', 'No_Campeao']].copy()
    comp_display.columns = ['Jogador', 'Equipe', 'Temporada', 'Eficiencia/Jogo', 'Campeao', 'No Campeao?']
    comp_display['No Campeao?'] = comp_display['No Campeao?'].map({True: '✅ Sim', False: '❌ Nao'})

    st.markdown(df_to_html_table(comp_display), unsafe_allow_html=True)

    divider()

    # ── Q9: Media Pts Time vs AP(%) ──
    section_header("📈 Media de Pontos do Elenco vs Aproveitamento (Q9)")

    media_time = (
        df[df['JO_TOTAL'] >= 10].groupby(['Equipe', 'Temporada'])['PTS_PORJOGO']
        .mean()
        .reset_index()
        .rename(columns={'PTS_PORJOGO': 'Media_Pts_Time'})
    )
    merge_q9 = media_time.merge(df_class, on=['Equipe', 'Temporada'], how='inner')
    corr_q9 = merge_q9['Media_Pts_Time'].corr(merge_q9['AP(%)'])

    col_q9_chart, col_q9_info = st.columns([2.5, 1])

    with col_q9_chart:
        fig_q9 = px.scatter(
            merge_q9, x='Media_Pts_Time', y='AP(%)',
            color_discrete_sequence=['#4ECDC4'],
            opacity=0.6,
            labels={'Media_Pts_Time': 'Media de Pontos por Jogo do Elenco', 'AP(%)': 'Aproveitamento (%)'},
            hover_data=['Equipe', 'Temporada'],
        )
        fig_q9.update_traces(
            marker=dict(size=7, line=dict(width=1, color='#1a1a2e')),
            selector=dict(mode='markers'),
        )
        # Trendline manual com numpy (sem statsmodels)
        x9 = merge_q9['Media_Pts_Time'].values
        y9 = merge_q9['AP(%)'].values
        mask9 = ~np.isnan(x9) & ~np.isnan(y9)
        coeffs9 = np.polyfit(x9[mask9], y9[mask9], 1)
        x9_line = np.linspace(x9[mask9].min(), x9[mask9].max(), 100)
        y9_line = np.polyval(coeffs9, x9_line)
        fig_q9.add_trace(go.Scatter(x=x9_line, y=y9_line, mode='lines', line=dict(color='#FF6B35', width=2, dash='dash'), showlegend=False))
        apply_chart_layout(fig_q9, f"Pontuacao Individual vs Sucesso Coletivo (r = {corr_q9:.4f})", height=480, showlegend=False)
        st.plotly_chart(fig_q9, use_container_width=True)

    with col_q9_info:
        st.markdown(info_card(
            "Correlacao de Pearson",
            "Media de pontos dos jogadores do elenco vs Aproveitamento do time.<br><br>"
            "Correlacao <strong>moderada</strong>: times com jogadores que pontuam mais tendem a vencer mais, "
            "mas defesa e coletividade tambem pesam.",
            big_number=f"{corr_q9:.4f}",
        ), unsafe_allow_html=True)

    divider()

    # ── Q11: Top-10 Pontos E Assistencias na mesma temporada ──
    section_header("🔄 Jogadores no Top-10 de Pontos E Assistencias (Q11)")
    st.markdown("*Na mesma temporada, entre jogadores com minimo de 20 jogos.*")

    filtro20 = df[df['JO_TOTAL'] >= 20].copy()
    filtro20['rank_pts'] = filtro20.groupby('Temporada')['PTS_PORJOGO'].rank(ascending=False, method='min')
    filtro20['rank_ast'] = filtro20.groupby('Temporada')['AS_PORJOGO'].rank(ascending=False, method='min')

    duplo_top10 = (
        filtro20[(filtro20['rank_pts'] <= 10) & (filtro20['rank_ast'] <= 10)]
        [['Jogador', 'Equipe', 'Temporada', 'PTS_PORJOGO', 'AS_PORJOGO', 'rank_pts', 'rank_ast']]
        .sort_values('Temporada')
        .reset_index(drop=True)
    )

    st.markdown(info_card(
        f"📋 Total de ocorrencias: {len(duplo_top10)}",
        "Jogadores que figuraram simultaneamente entre os 10 maiores pontuadores e 10 maiores assistentes da temporada.",
    ), unsafe_allow_html=True)

    # Bubble chart
    fig_q11 = px.scatter(
        duplo_top10, x='PTS_PORJOGO', y='AS_PORJOGO',
        color_discrete_sequence=['#FF6B35'],
        hover_data=['Equipe', 'Temporada', 'rank_pts', 'rank_ast'],
        labels={'PTS_PORJOGO': 'Pontos por Jogo', 'AS_PORJOGO': 'Assistencias por Jogo'},
        text='Jogador',
    )
    fig_q11.update_traces(
        marker=dict(size=12, line=dict(width=1, color='#0E1117')),
        textposition='top center', textfont=dict(size=10, color='#e0e0e0'),
    )
    apply_chart_layout(fig_q11, "Jogadores Mais Completos Ofensivamente", height=520, showlegend=False)
    st.plotly_chart(fig_q11, use_container_width=True)

    # Tabela
    display_q11 = duplo_top10.copy()
    display_q11.columns = ['Jogador', 'Equipe', 'Temporada', 'Pts/Jogo', 'Ast/Jogo', 'Rank Pts', 'Rank Ast']
    display_q11['Rank Pts'] = display_q11['Rank Pts'].astype(int)
    display_q11['Rank Ast'] = display_q11['Rank Ast'].astype(int)
    st.markdown(df_to_html_table(display_q11), unsafe_allow_html=True)

    divider()

    # ── Q14: MVPs por equipe com classificacao ──
    section_header("🏆 MVPs por Equipe e Classificacao (Q14)")

    mvp_class = (
        df[df['MVP'] == 1.0][['Jogador', 'Equipe', 'Temporada']]
        .merge(df_class, on=['Equipe', 'Temporada'], how='left')
        [['Jogador', 'Equipe', 'Temporada', 'Classificação', 'AP(%)']]
        .sort_values('Temporada', ascending=False)
        .reset_index(drop=True)
    )
    mvp_class.index = range(1, len(mvp_class) + 1)

    class_media = mvp_class['Classificação'].mean()

    col_q14_chart, col_q14_tbl = st.columns([1.2, 1])

    with col_q14_chart:
        mvps_equipe = (
            df[df['MVP'] == 1.0]
            .groupby('Equipe')
            .agg(total_mvps=('MVP', 'count'))
            .sort_values('total_mvps', ascending=True)
            .reset_index()
        )
        fig_q14 = px.bar(
            mvps_equipe, x='total_mvps', y='Equipe', orientation='h',
            color_discrete_sequence=['#FF6B35'],
            text='total_mvps',
        )
        fig_q14.update_traces(textposition='outside', textfont=dict(color='#e0e0e0', size=14))
        fig_q14.update_coloraxes(showscale=False)
        fig_q14.update_layout(yaxis_title='')
        apply_chart_layout(fig_q14, "MVPs Acumulados por Equipe", height=400, showlegend=False)
        st.plotly_chart(fig_q14, use_container_width=True)

        st.markdown(info_card(
            "📊 Classificacao Media do Time do MVP",
            f"Os MVPs jogam em times que terminam, em media, na "
            f"<strong>{class_media:.1f}a posicao</strong> — e em "
            f"<strong>{int((mvp_class['Classificação'] == 1).sum())} de {len(mvp_class)}</strong> temporadas "
            "o MVP estava no 1o colocado. O premio individual anda junto do sucesso coletivo.",
            big_number=f"{class_media:.1f}o lugar",
        ), unsafe_allow_html=True)

    with col_q14_tbl:
        display_q14 = mvp_class.copy()
        display_q14.columns = ['Jogador', 'Equipe', 'Temporada', 'Classificacao', 'AP(%)']
        st.markdown(df_to_html_table(display_q14), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGINA: CONSISTENCIA E EVOLUCAO
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Consistencia e Evolucao":
    st.markdown("# 📈 Consistencia e Evolucao")
    st.markdown("*Jogadores confiaveis e a evolucao tecnica da liga ao longo dos anos.*")
    divider()

    # ── Q12: Top 10 Jogadores Mais Consistentes ──
    section_header("🎯 Top 10 Jogadores Mais Consistentes (Q12)")
    st.markdown("*Menor desvio padrao de pontos por jogo entre temporadas (min. 4 temporadas, media >= 5 pts).*")

    consistencia = (
        df[df['JO_TOTAL'] >= 15]
        .groupby('Jogador')
        .agg(
            temporadas=('Temporada', 'count'),
            media_pts=('PTS_PORJOGO', 'mean'),
            desvio_pts=('PTS_PORJOGO', 'std'),
        )
        .query('temporadas >= 4 and media_pts >= 5')
        .reset_index()
        .sort_values(['desvio_pts', 'Jogador'])
        .round(2)
        .head(10)
    )

    col_q12_chart, col_q12_tbl = st.columns([1.5, 1])

    with col_q12_chart:
        cons_chart = consistencia.sort_values('desvio_pts', ascending=False)
        fig_q12 = px.bar(
            cons_chart, x='desvio_pts', y='Jogador', orientation='h',
            color_discrete_sequence=['#4ECDC4'],
            text=cons_chart['desvio_pts'].apply(lambda x: f"{x:.2f}"),
            hover_data=['temporadas', 'media_pts'],
        )
        fig_q12.update_traces(textposition='outside', textfont=dict(color='#e0e0e0', size=12))
        fig_q12.update_coloraxes(showscale=False)
        fig_q12.update_layout(yaxis_title='', xaxis_title='Desvio Padrao (menor = mais consistente)')
        apply_chart_layout(fig_q12, "Jogadores Mais Consistentes — Menor Desvio Padrao de Pts/Jogo", height=460, showlegend=False)
        # Invert color scale direction - lower is better
        st.plotly_chart(fig_q12, use_container_width=True)

    with col_q12_tbl:
        display_q12 = consistencia.copy()
        display_q12.columns = ['Jogador', 'Temporadas', 'Media Pts/Jogo', 'Desvio Padrao']
        st.markdown(df_to_html_table(display_q12), unsafe_allow_html=True)

        st.markdown(info_card(
            "📊 O que significa?",
            "Um baixo desvio padrao indica que o jogador entrega um nivel <strong>previsivel e confiavel</strong> "
            "de pontuacao ao longo de multiplas temporadas — extremamente valioso para equipes que buscam resultados estaveis.",
        ), unsafe_allow_html=True)

    divider()

    # ── Q13: Indice de Qualidade Tecnica (multi-line) ──
    section_header("📊 Nivel Tecnico da Liga por Temporada (Q13)")
    st.markdown("*Indice composto: soma de eficiencia, pontuacao, aproveitamento 2P e 3P normalizados (escala 0–4). Melhor temporada: 2009-10.*")

    filtro_tecnico = df[df['JO_TOTAL'] >= 15]
    nivel_tecnico = (
        filtro_tecnico.groupby('Temporada')
        .agg(
            media_ef=('EF_PORJOGO', 'mean'),
            media_pts=('PTS_PORJOGO', 'mean'),
            media_2p_pct=('2P%_PORJOGO', 'mean'),
            media_3p_pct=('3P%_PORJOGO', 'mean'),
        )
    )
    for col in ['media_ef', 'media_pts', 'media_2p_pct', 'media_3p_pct']:
        rng = nivel_tecnico[col].max() - nivel_tecnico[col].min()
        if rng == 0:
            nivel_tecnico[f'{col}_norm'] = 0
        else:
            nivel_tecnico[f'{col}_norm'] = (nivel_tecnico[col] - nivel_tecnico[col].min()) / rng

    nivel_tecnico['indice_qualidade'] = (
        nivel_tecnico['media_ef_norm'] + nivel_tecnico['media_pts_norm'] +
        nivel_tecnico['media_2p_pct_norm'] + nivel_tecnico['media_3p_pct_norm']
    ).round(3)

    nt = nivel_tecnico.reset_index()

    col_q13a, col_q13b = st.columns([1.6, 1])

    with col_q13a:
        fig_q13 = go.Figure()
        components = {
            'Eficiencia (norm)': ('media_ef_norm', '#3987e5'),
            'Pontuacao (norm)': ('media_pts_norm', '#c98500'),
            'Aprov. 2P (norm)': ('media_2p_pct_norm', '#008300'),
            'Aprov. 3P (norm)': ('media_3p_pct_norm', '#d55181'),
        }
        for name, (col, color) in components.items():
            fig_q13.add_trace(go.Scatter(
                x=nt['Temporada'], y=nt[col],
                mode='lines+markers', name=name,
                line=dict(color=color, width=2), marker=dict(size=6, color=color),
                hovertemplate=f'<b>{name}</b><br>%{{x}}: %{{y:.3f}}<extra></extra>',
            ))
        apply_chart_layout(fig_q13, "Componentes Normalizados (0-1)", height=480)
        fig_q13.update_xaxes(type='category', categoryorder='array', categoryarray=nt['Temporada'].tolist(), tickangle=-45)
        fig_q13.update_layout(legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5, font=dict(size=11)))
        st.plotly_chart(fig_q13, use_container_width=True)

    with col_q13b:
        fig_q13c = go.Figure(go.Scatter(
            x=nt['Temporada'], y=nt['indice_qualidade'],
            mode='lines+markers', line=dict(color='#FF6B35', width=3),
            marker=dict(size=8, color='#FF6B35'), fill='tozeroy', fillcolor='rgba(255, 107, 53, 0.10)',
            hovertemplate='<b>%{x}</b><br>Indice: %{y:.3f}<extra></extra>',
        ))
        apply_chart_layout(fig_q13c, "Indice Composto (0-4)", height=480, showlegend=False)
        fig_q13c.update_xaxes(type='category', categoryorder='array', categoryarray=nt['Temporada'].tolist(), tickangle=-45)
        st.plotly_chart(fig_q13c, use_container_width=True)

    # Ranking table
    ranking_nt = nt[['Temporada', 'media_ef', 'media_pts', 'media_2p_pct', 'media_3p_pct', 'indice_qualidade']].copy()
    for c in ['media_ef', 'media_pts', 'media_2p_pct', 'media_3p_pct']:
        ranking_nt[c] = ranking_nt[c].round(2)
    ranking_nt = ranking_nt.sort_values('indice_qualidade', ascending=False).reset_index(drop=True)
    ranking_nt.columns = ['Temporada', 'Media Efic.', 'Media Pts', 'Aprov. 2P (%)', 'Aprov. 3P (%)', 'Indice']
    st.markdown("**Ranking de Temporadas por Nivel Tecnico:**")
    st.markdown(df_to_html_table(ranking_nt), unsafe_allow_html=True)

    divider()

    # ── Timeline de Campeoes ──
    section_header("🏆 Timeline de Campeoes do NBB")

    campeoes_timeline = (
        df_class[df_class['Classificação'] == 1][['Temporada', 'Equipe', 'AP(%)']]
        .sort_values('Temporada')
        .reset_index(drop=True)
    )

    fig_timeline = go.Figure()

    fig_timeline.add_trace(go.Scatter(
        x=campeoes_timeline['Temporada'],
        y=campeoes_timeline['AP(%)'],
        mode='markers+text',
        name='Campeao',
        marker=dict(size=16, color='#FF6B35', line=dict(width=2, color='white'), symbol='diamond'),
        text=campeoes_timeline['Equipe'],
        textposition='top center',
        textfont=dict(size=10, color='#e0e0e0'),
        hovertemplate='<b>%{text}</b><br>Temporada: %{x}<br>Aproveitamento: %{y}%<extra></extra>',
    ))

    todas_temporadas = sorted(campeoes_timeline['Temporada'].unique().tolist())
    apply_chart_layout(fig_timeline, "Campeoes do NBB e Aproveitamento (%)", height=450, showlegend=False)
    fig_timeline.update_xaxes(type='category', categoryorder='array', categoryarray=todas_temporadas, tickangle=-45)
    fig_timeline.update_layout(yaxis_title='Aproveitamento (%)')
    st.plotly_chart(fig_timeline, use_container_width=True)

    # Table
    display_timeline = campeoes_timeline.copy()
    display_timeline.columns = ['Temporada', 'Campeao', 'Aproveitamento (%)']
    st.markdown(df_to_html_table(display_timeline), unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="footer">'
    'Dashboard NBB — Analise de Dados do Novo Basquete Brasil (2008-2022) | Portfolio de Data Science'
    '</div>',
    unsafe_allow_html=True,
)
