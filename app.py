import streamlit as st
from streamlit.components.v1 import html
from modules.scraper import scrape_keywords_ultimate
from modules.sitemap import generate_sitemap_ultimate, render_mermaid_3d
from modules.personas import generate_personas_ultimate
from modules.design import define_design_identity_ultimate
from modules.content import build_content_table_ultimate, render_mermaid_content
from modules.gemini import init_gemini, check_gemini_status, suggest_improvements
from modules.ui import render_header, render_step_nav, render_keyword_viz, render_logs
from modules.checks import validate_keywords, validate_sitemap, validate_content
from modules.clustering import cluster_keywords
from modules.export import export_all_formats_ultimate
import pandas as pd
from jinja2 import Environment, FileSystemLoader
import os
import json

# Initialisation explicite de st.session_state
def initialize_session_state():
    if 'data' not in st.session_state:
        st.session_state['data'] = {
            "keywords": [], "clusters": {}, "sitemap": {}, "personas": [], "design": {}, "content_table": []
        }
    if 'logs' not in st.session_state:
        st.session_state['logs'] = []
    if 'step' not in st.session_state:
        st.session_state['step'] = "Mots-clés"

# Initialisation
st.set_page_config(page_title="Zatify - Ultime", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
    <link rel="stylesheet" href="/static/style.css">
    <script src="https://unpkg.com/mermaid@10/dist/mermaid.min.js"></script>
    <script>mermaid.initialize({{startOnLoad: true, theme: 'dark'}});</script>
""", unsafe_allow_html=True)
initialize_session_state()

# Gemini
if 'GEMINI_API_KEY' not in st.secrets:
    st.error("Ajoutez votre clé API Gemini dans secrets.toml")
    st.stop()
gemini_client = init_gemini(st.secrets['GEMINI_API_KEY'])
gemini_status = check_gemini_status(gemini_client)
st.sidebar.markdown(f"**Gemini**: {'🟢 Actif' if gemini_status else '🔴 Inactif'}")

# Header
render_header()

# Navigation
steps = ["Mots-clés", "Clusters", "Plan de site", "Personas", "Design", "Tableau de contenu"]
render_step_nav(steps)

# Logs
render_logs()

# Étape 1 : Mots-clés
if st.session_state['step'] == "Mots-clés":
    st.subheader("Étape 1 : Générer vos Mots-clés")
    col1, col2 = st.columns([1, 2])
    with col1:
        keywords_input = st.text_area("Mots-clés initiaux", value="\n".join(st.session_state['data']['keywords']) or "recettes bio\ncuisine rapide", height=150)
        sources = st.multiselect("Sources", ["Google Suggest", "People Also Ask", "Reddit", "Quora", "Twitter"], default=["Google Suggest", "People Also Ask"])
        target_count = st.number_input("Nombre exact de mots-clés", min_value=50, max_value=5000, value=100, step=50)
        min_volume = st.slider("Volume min", 100, 10000, 1000)
        max_competition = st.slider("Concurrence max (0-1)", 0.0, 1.0, 0.5)
    with col2:
        progress_bar = st.progress(0)
        status_text = st.empty()
        live_table = st.empty()
        source_display = st.empty()
        if st.button("Scraper"):
            keywords = [k.strip() for k in keywords_input.split('\n') if k.strip()]
            def update_progress(progress):
                progress_bar.progress(progress)
            def update_status(text):
                status_text.text(text)
                st.session_state['logs'].append(text)
            def update_live(keywords_list, sources_dict):
                df = pd.DataFrame({"Mots-clés": keywords_list})
                df["Source"] = ["Google Suggest" if "Google Suggest" in sources and i < sources_dict["Google Suggest"] else 
                                "People Also Ask" if "People Also Ask" in sources and i < sources_dict["Google Suggest"] + sources_dict["People Also Ask"] else 
                                "Gemini" if i < sources_dict["Google Suggest"] + sources_dict["People Also Ask"] + sources_dict["Gemini"] else 
                                "Fallback" for i in range(len(keywords_list))]
                live_table.dataframe(df, height=300)
                source_display.write(f"Breakdown des sources : {sources_dict}")

            enriched_keywords, source_counts = scrape_keywords_ultimate(
                gemini_client, keywords, sources, 
                target_count=target_count, 
                min_volume=min_volume, 
                max_competition=max_competition,
                progress_callback=update_progress,
                status_callback=update_status,
                live_update_callback=update_live
            )
            st.session_state['data']['keywords'] = enriched_keywords
            st.session_state['logs'].append(f"Généré {len(enriched_keywords)} mots-clés")
            source_display.write(f"Breakdown final des sources : {source_counts}")
            render_keyword_viz(enriched_keywords)
        if st.session_state['data']['keywords']:
            edited_keywords = st.text_area("Modifier", value="\n".join(st.session_state['data']['keywords']), height=300)
            live_table.dataframe(pd.DataFrame({"Mots-clés": st.session_state['data']['keywords'], "Source": "Validé"}), height=300)
            live_count = st.write(f"Mots-clés actuels : {len(st.session_state['data']['keywords'])}/{target_count}")
            if st.button("Valider"):
                final_keywords = [k.strip() for k in edited_keywords.split('\n') if k.strip()]
                if validate_keywords(final_keywords, min_count=target_count // 2):
                    st.session_state['data']['keywords'] = final_keywords
                    st.session_state['step'] = "Clusters"
                    st.rerun()
                else:
                    st.error(f"Nombre de mots-clés insuffisant (<{target_count // 2}).")

# Étape 2 : Clusters
elif st.session_state['step'] == "Clusters":
    st.subheader("Étape 2 : Clustering Sémantique")
    if st.button("Générer Clusters"):
        clusters = cluster_keywords(gemini_client, st.session_state['data']['keywords'])
        st.session_state['data']['clusters'] = clusters
        st.session_state['logs'].append(f"Clusters générés : {len(clusters)}")
    if st.session_state['data']['clusters']:
        edited_clusters = st.text_area("Modifier Clusters (JSON)", value=str(st.session_state['data']['clusters']), height=300)
        st.write("Visualisation des clusters (simplifiée) :")
        for cluster, kws in st.session_state['data']['clusters'].items():
            st.write(f"{cluster}: {', '.join(kws[:5])}...")
        if st.button("Valider"):
            st.session_state['data']['clusters'] = eval(edited_clusters)
            st.session_state['step'] = "Plan de site"
            st.rerun()

# Étape 3 : Plan de site
elif st.session_state['step'] == "Plan de site":
    st.subheader("Étape 3 : Plan de site Anti-Cannibalisation")
    col1, col2 = st.columns([1, 2])
    with col1:
        structure = st.selectbox("Structure", ["Hiérarchique", "Silo", "Hybride"], index=1)  # "Silo" par défaut
        max_pages = st.slider("Pages max", 20, 200, 50)
        if st.button("Générer"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            live_table = st.empty()
            def update_progress(progress):
                progress_bar.progress(progress)
            def update_status(text):
                status_text.text(text)
                st.session_state['logs'].append(text)
            def update_live(sitemap_dict, source_info):
                df = pd.DataFrame(sitemap_dict['Accueil'])
                df["Source"] = source_info
                live_table.dataframe(df, height=300)

            sitemap = generate_sitemap_ultimate(
                gemini_client, st.session_state['data']['keywords'], st.session_state['data']['clusters'], 
                structure, max_pages,
                progress_callback=update_progress,
                status_callback=update_status,
                live_update_callback=update_live
            )
            st.session_state['data']['sitemap'] = sitemap
            st.session_state['logs'].append(f"Plan généré : {len(sitemap['Accueil'])} pages")
    with col2:
        if st.session_state['data']['sitemap']:
            st.write("Aperçu textuel du plan :")
            st.json(st.session_state['data']['sitemap'])  # Pour débogage
            edited_sitemap = st.text_area("Modifier (JSON)", value=str(st.session_state['data']['sitemap']), height=300)
            st.subheader("Mindmap visuelle :")
            mermaid_code = render_mermaid_3d(st.session_state['data']['sitemap'])
            st.components.v1.html(
                f"""
                <div id="mermaidChart" class="mermaid">
                    {mermaid_code}
                </div>
                <script src="https://unpkg.com/mermaid@10/dist/mermaid.min.js"></script>
                <script>
                    mermaid.initialize({{startOnLoad: true, theme: 'dark'}});
                    mermaid.run({{querySelector: '#mermaidChart'}});
                </script>
                """,
                height=600
            )
            suggestions = suggest_improvements(gemini_client, f"Plan : {st.session_state['data']['sitemap']}")
            st.write("Suggestions IA :", suggestions)
            if st.button("Valider"):
                final_sitemap = eval(edited_sitemap)
                if validate_sitemap(final_sitemap, st.session_state['data']['keywords']):
                    st.session_state['data']['sitemap'] = final_sitemap
                    st.session_state['step'] = "Personas"
                    st.rerun()
                else:
                    st.error("Cannibalisation ou incohérence détectée.")

# Étape 4 : Personas
elif st.session_state['step'] == "Personas":
    st.subheader("Étape 4 : Personas Prédictifs")
    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("Générer"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            live_table = st.empty()
            def update_progress(progress):
                progress_bar.progress(progress)
            def update_status(text):
                status_text.text(text)
                st.session_state['logs'].append(text)
            def update_live(personas_list, source_info):
                df = pd.DataFrame(personas_list)
                df["Source"] = source_info
                live_table.dataframe(df, height=300)

            personas = generate_personas_ultimate(
                gemini_client, st.session_state['data']['keywords'], st.session_state['data']['sitemap'],
                progress_callback=update_progress,
                status_callback=update_status,
                live_update_callback=update_live
            )
            st.session_state['data']['personas'] = personas
            st.session_state['logs'].append(f"Personas générés : {len(personas)}")
    with col2:
        if st.session_state['data']['personas']:
            edited_personas = st.text_area("Modifier (JSON)", value=str(st.session_state['data']['personas']), height=300)
            st.subheader("Aperçu des personas :")
            st.json(st.session_state['data']['personas'])
            if st.button("Valider"):
                final_personas = eval(edited_personas)
                st.session_state['data']['personas'] = final_personas
                st.session_state['step'] = "Design"
                st.rerun()

# Étape 5 : Design
elif st.session_state['step'] == "Design":
    st.subheader("Étape 5 : Identité Design")
    col1, col2 = st.columns([1, 2])
    with col1:
        style = st.selectbox("Style", ["Minimaliste", "Futuriste", "Chaleureux", "Audacieux"], index=1)
        if st.button("Générer"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            live_table = st.empty()
            def update_progress(progress):
                progress_bar.progress(progress)
            def update_status(text):
                status_text.text(text)
                st.session_state['logs'].append(text)
            def update_live(design_list, source_info):
                df = pd.DataFrame([design_list[0]])  # Une seule ligne car design est un dictionnaire unique
                df["Source"] = source_info
                live_table.dataframe(df, height=300)

            design = define_design_identity_ultimate(
                gemini_client, st.session_state['data']['keywords'], st.session_state['data']['sitemap'], style,
                progress_callback=update_progress,
                status_callback=update_status,
                live_update_callback=update_live
            )
            st.session_state['data']['design'] = design
            st.session_state['logs'].append("Design généré avec succès")
    with col2:
        if st.session_state['data']['design']:
            edited_design = st.text_area("Modifier (JSON)", value=str(st.session_state['data']['design']), height=200)
            st.subheader("Aperçu du design :")
            st.json(st.session_state['data']['design'])
            if st.button("Valider"):
                final_design = eval(edited_design)
                st.session_state['data']['design'] = final_design
                st.session_state['step'] = "Tableau de contenu"
                st.rerun()

# Étape 6 : Tableau de contenu
elif st.session_state['step'] == "Tableau de contenu":
    st.subheader("Étape 6 : Tableau Ultime")
    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("Générer"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            live_table = st.empty()
            def update_progress(progress):
                progress_bar.progress(progress)
            def update_status(text):
                status_text.text(text)
                st.session_state['logs'].append(text)
            def update_live(content_list, source_info):
                df = pd.DataFrame(content_list)
                df["Source"] = source_info
                live_table.dataframe(df, height=500)

            content_table = build_content_table_ultimate(
                gemini_client, st.session_state['data']['sitemap'], 
                st.session_state['data']['personas'], st.session_state['data']['design'],
                progress_callback=update_progress,
                status_callback=update_status,
                live_update_callback=update_live
            )
            st.session_state['data']['content_table'] = content_table
            st.session_state['logs'].append(f"Tableau généré : {len(content_table)} lignes")
    with col2:
        if st.session_state['data']['content_table']:
            st.subheader("Tableau de contenu final")
            df = pd.DataFrame(st.session_state['data']['content_table'])
            st.dataframe(df, height=500)
            # Export JSON et CSV
            col_export1, col_export2 = st.columns(2)
            with col_export1:
                if st.button("Exporter JSON"):
                    json_str = json.dumps(st.session_state['data']['content_table'], ensure_ascii=False, indent=2)
                    st.download_button("Télécharger JSON", json_str, "content_table.json", "application/json")
            with col_export2:
                if st.button("Exporter CSV"):
                    csv_str = df.to_csv(index=False)
                    st.download_button("Télécharger CSV", csv_str, "content_table.csv", "text/csv")
            # Édition
            edited_table = st.text_area("Modifier (CSV)", value=df.to_csv(index=False), height=300)
            # Mindmap Mermaid
            st.subheader("Mindmap du contenu")
            mermaid_code = render_mermaid_content(st.session_state['data']['content_table'])
            st.components.v1.html(
                f"""
                <div id="mermaidContent" class="mermaid" style="width: 100%; height: 100%;">
                    {mermaid_code}
                </div>
                <button onclick="document.getElementById('mermaidContent').requestFullscreen()">Plein écran</button>
                <script src="https://unpkg.com/mermaid@10/dist/mermaid.min.js"></script>
                <script>
                    mermaid.initialize({{startOnLoad: true, theme: 'dark'}});
                    mermaid.run({{querySelector: '#mermaidContent'}});
                </script>
                """,
                height=600
            )
            if st.button("Valider et exporter"):
                df = pd.read_csv(pd.compat.StringIO(edited_table))
                if validate_content(df):
                    st.session_state['data']['content_table'] = df.to_dict('records')
                    export_all_formats_ultimate(st.session_state['data'])
                    st.success("Exporté dans export/ !")
                else:
                    st.error("Erreurs dans le tableau (SEO ou cohérence).")