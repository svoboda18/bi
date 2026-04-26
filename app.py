import streamlit as st
import pandas as pd
import plotly.express as px
from db import get_con

st.set_page_config(page_title="SOCIALLYTICS BI", layout="wide")
st.title("SOCIALLYTICS — Dashboard BI · Friendly+")

con = get_con()

# ── Sidebar filters ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Filtres")
    annees = pd.read_sql("SELECT IdAnnee, Annee FROM D_Annee ORDER BY Annee DESC", con)
    sel_annee = st.selectbox("Année", ["Toutes"] + annees["Annee"].tolist())
    cats = pd.read_sql("SELECT IdCategorie, NomCategorie FROM D_Categorie", con)
    sel_cat = st.selectbox("Catégorie", ["Toutes"] + cats["NomCategorie"].tolist())
    profils = pd.read_sql("SELECT IdProfil, NomProfil FROM D_Profil", con)
    sel_profil = st.selectbox("Profil membre", ["Tous"] + profils["NomProfil"].tolist())

def where(prefix=""):
    conds = []
    if sel_annee != "Toutes":
        conds.append(f"an.Annee = {sel_annee}")
    if sel_cat != "Toutes":
        conds.append(f"cat.NomCategorie = '{sel_cat}'")
    if sel_profil != "Tous":
        conds.append(f"pr.NomProfil = '{sel_profil}'")
    return ("WHERE " + " AND ".join(conds)) if conds else ""

BASE_JOINS = """
FROM F_Interaction f
JOIN D_TypeAction  ta  ON f.IdTypeAction  = ta.IdTypeAction
JOIN D_Publicite   p   ON f.IdPub         = p.IdPub
JOIN D_Annonceur   a   ON p.IdAnnonceur   = a.IdAnnonceur
JOIN D_Membre      m   ON f.IdMembre      = m.IdMembre
JOIN D_Profil      pr  ON m.IdProfil      = pr.IdProfil
JOIN D_Region      r   ON m.IdRegion      = r.IdRegion
JOIN D_Temps       t   ON f.IdTemps       = t.IdTemps
JOIN D_Mois        mo  ON t.IdMois        = mo.IdMois
JOIN D_Trimestre   tr  ON mo.IdTrimestre  = tr.IdTrimestre
JOIN D_Annee       an  ON tr.IdAnnee      = an.IdAnnee
JOIN D_Contenu     c   ON f.IdContenu     = c.IdContenu
JOIN D_Createur    cr  ON c.IdCreateur    = cr.IdCreateur
JOIN D_Categorie   cat ON cr.IdCategorie  = cat.IdCategorie
"""

# ═══════════════════════════════════════════════════════════════════════════════
# Q1 — Interactions
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.subheader("Q1 — Interactions par type, annonceur, région et catégorie")

q_kpi = f"""
SELECT
    COUNT(*) AS nb_interactions,
    SUM(CASE WHEN ta.TypeAction='cliquer' THEN 1 ELSE 0 END) AS clics,
    SUM(CASE WHEN ta.TypeAction='skip'    THEN 1 ELSE 0 END) AS skips,
    SUM(CASE WHEN ta.TypeAction='reagir'  THEN 1 ELSE 0 END) AS reactions
{BASE_JOINS} {where()}
"""
kpi = pd.read_sql(q_kpi, con).iloc[0]
c1,c2,c3,c4 = st.columns(4)
c1.metric("Total interactions",  f"{int(kpi.nb_interactions):,}")
c2.metric("Clics",               f"{int(kpi.clics):,}")
c3.metric("Skips",               f"{int(kpi.skips):,}")
c4.metric("Réactions",           f"{int(kpi.reactions):,}")

col_a, col_b = st.columns(2)

with col_a:
    q = f"""
    SELECT ta.TypeAction AS Type, cat.NomCategorie AS Categorie, COUNT(*) AS N
    {BASE_JOINS} {where()}
    GROUP BY ta.TypeAction, cat.NomCategorie
    """
    df = pd.read_sql(q, con)
    fig = px.bar(df, x="Categorie", y="N", color="Type", barmode="group",
                 title="Interactions par type et catégorie",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(legend_title_text="Type", margin=dict(t=40,b=0))
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    q = f"""
    SELECT a.NomAnnonceur AS Annonceur,
           SUM(CASE WHEN ta.TypeAction='cliquer' THEN 1 ELSE 0 END) AS Clics
    {BASE_JOINS} {where()}
    GROUP BY a.NomAnnonceur ORDER BY Clics DESC
    """
    df = pd.read_sql(q, con)
    fig = px.pie(df, names="Annonceur", values="Clics",
                 title="Clics par annonceur", hole=0.4)
    fig.update_layout(margin=dict(t=40,b=0))
    st.plotly_chart(fig, use_container_width=True)

q = f"""
SELECT r.NomRegion AS Region, mo.NomMois AS Mois, mo.Mois AS MoisN,
       ta.TypeAction AS Type, COUNT(*) AS N
{BASE_JOINS} {where()}
GROUP BY r.NomRegion, mo.NomMois, mo.Mois, ta.TypeAction
ORDER BY mo.Mois
"""
df = pd.read_sql(q, con)
if not df.empty:
    df_line = df.groupby(["Mois","MoisN","Region"])["N"].sum().reset_index().sort_values("MoisN")
    fig = px.line(df_line, x="Mois", y="N", color="Region",
                  title="Interactions par région et période",
                  markers=True)
    fig.update_layout(margin=dict(t=40,b=0))
    st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# Q2 — Top créateurs
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.subheader("Q2 — Classement des créateurs générateurs de clics")

top_n = st.slider("Top N créateurs", 5, 20, 10)
q = f"""
SELECT cr.NomCreateur AS Créateur, cat.NomCategorie AS Catégorie,
       an.Annee AS Année,
       SUM(CASE WHEN ta.TypeAction='cliquer' THEN 1 ELSE 0 END) AS Clics
{BASE_JOINS} {where()}
GROUP BY cr.NomCreateur, cat.NomCategorie, an.Annee
ORDER BY Clics DESC LIMIT {top_n}
"""
df = pd.read_sql(q, con)
col_a, col_b = st.columns([2,1])
with col_a:
    fig = px.bar(df, x="Clics", y="Créateur", orientation="h",
                 color="Catégorie", title=f"Top {top_n} créateurs",
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    fig.update_layout(yaxis=dict(autorange="reversed"), margin=dict(t=40,b=0))
    st.plotly_chart(fig, use_container_width=True)
with col_b:
    st.dataframe(df.reset_index(drop=True), use_container_width=True, height=350)

# ═══════════════════════════════════════════════════════════════════════════════
# Q3 — Visionnage
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.subheader("Q3 — Temps de visionnage par pub, annonceur, région, période")

q_vkpi = f"""
SELECT SUM(f.DureeVisionnage) AS total_sec,
       AVG(f.DureeVisionnage) AS avg_sec,
       COUNT(*) AS nb
{BASE_JOINS} {where()}
"""
vkpi = pd.read_sql(q_vkpi, con).iloc[0]
v1,v2,v3 = st.columns(3)
v1.metric("Visionnage total",        f"{int(vkpi.total_sec or 0)//60:,} min")
v2.metric("Durée moy. / interaction", f"{round(vkpi.avg_sec or 0)} s")
v3.metric("Interactions analysées",  f"{int(vkpi.nb or 0):,}")

col_a, col_b = st.columns(2)
with col_a:
    q = f"""
    SELECT p.NomPub AS Pub, a.NomAnnonceur AS Annonceur,
           SUM(f.DureeVisionnage)/60.0 AS Minutes
    {BASE_JOINS} {where()}
    GROUP BY p.NomPub, a.NomAnnonceur ORDER BY Minutes DESC LIMIT 10
    """
    df = pd.read_sql(q, con)
    df["Minutes"] = df["Minutes"].round(1)
    fig = px.bar(df, x="Minutes", y="Pub", orientation="h", color="Annonceur",
                 title="Visionnage total par pub (min)",
                 color_discrete_sequence=px.colors.qualitative.Set1)
    fig.update_layout(yaxis=dict(autorange="reversed"), margin=dict(t=40,b=0))
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    q = f"""
    SELECT pr.NomProfil AS Profil, AVG(f.DureeVisionnage) AS MoySeconde
    {BASE_JOINS} {where()}
    GROUP BY pr.NomProfil
    """
    df = pd.read_sql(q, con)
    df["MoySeconde"] = df["MoySeconde"].round(1)
    fig = px.bar(df, x="Profil", y="MoySeconde",
                 title="Durée moy. par profil membre (s)",
                 color="Profil",
                 color_discrete_sequence=px.colors.qualitative.Pastel1)
    fig.update_layout(showlegend=False, margin=dict(t=40,b=0))
    st.plotly_chart(fig, use_container_width=True)

q = f"""
SELECT r.NomRegion AS Region, mo.NomMois AS Mois, mo.Mois AS MoisN,
       SUM(f.DureeVisionnage)/60.0 AS Minutes
{BASE_JOINS} {where()}
GROUP BY r.NomRegion, mo.NomMois, mo.Mois ORDER BY mo.Mois
"""
df = pd.read_sql(q, con)
if not df.empty:
    df["Minutes"] = df["Minutes"].round(1)
    fig = px.line(df, x="Mois", y="Minutes", color="Region",
                  title="Visionnage mensuel par région (min)", markers=True)
    fig.update_layout(margin=dict(t=40,b=0))
    st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# Q4 — Revenus
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.subheader("Q4 — Revenus générés (DZD)")

q_rkpi = f"""
SELECT SUM(f.Revenu) AS total_rev,
       MAX(f.Revenu) AS max_rev
{BASE_JOINS} {where()}
"""
rkpi = pd.read_sql(q_rkpi, con).iloc[0]
r1,r2,r3 = st.columns(3)
r1.metric("Revenus totaux",    f"{int(rkpi.total_rev or 0):,} DZD")
r2.metric("Revenu max (1 tx)", f"{int(rkpi.max_rev or 0):,} DZD")
r3.metric("Rev. moy / inter.", f"{int((rkpi.total_rev or 0)/(vkpi.nb or 1)):,} DZD")

col_a, col_b = st.columns(2)
with col_a:
    q = f"""
    SELECT a.NomAnnonceur AS Annonceur, cat.NomCategorie AS Catégorie,
           ROUND(SUM(f.Revenu)) AS Revenu
    {BASE_JOINS} {where()}
    GROUP BY a.NomAnnonceur, cat.NomCategorie ORDER BY Revenu DESC
    """
    df = pd.read_sql(q, con)
    fig = px.bar(df, x="Annonceur", y="Revenu", color="Catégorie",
                 title="Revenus par annonceur et catégorie (DZD)",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(margin=dict(t=40,b=0),
                      yaxis_tickformat=",.0f")
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    q = f"""
    SELECT mo.NomMois AS Mois, mo.Mois AS MoisN,
           cat.NomCategorie AS Catégorie,
           ROUND(SUM(f.Revenu)) AS Revenu
    {BASE_JOINS} {where()}
    GROUP BY mo.NomMois, mo.Mois, cat.NomCategorie ORDER BY mo.Mois
    """
    df = pd.read_sql(q, con)
    fig = px.line(df, x="Mois", y="Revenu", color="Catégorie",
                  title="Revenus mensuels par catégorie (DZD)", markers=True)
    fig.update_layout(margin=dict(t=40,b=0),
                      yaxis_tickformat=",.0f")
    st.plotly_chart(fig, use_container_width=True)

q = f"""
SELECT pr.NomProfil AS Profil, cat.NomCategorie AS Catégorie,
       ROUND(SUM(f.Revenu)) AS Revenu
{BASE_JOINS} {where()}
GROUP BY pr.NomProfil, cat.NomCategorie ORDER BY Revenu DESC
"""
df = pd.read_sql(q, con)
fig = px.bar(df, x="Profil", y="Revenu", color="Catégorie",
             title="Revenus par profil membre et catégorie (DZD)",
             barmode="group",
             color_discrete_sequence=px.colors.qualitative.Pastel)
fig.update_layout(margin=dict(t=40,b=0), yaxis_tickformat=",.0f")
st.plotly_chart(fig, use_container_width=True)

st.caption("SOCIALLYTICS BI · Friendly+ · Données simulées à des fins pédagogiques")
