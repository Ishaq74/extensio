import json
from modules.gemini import generate_with_gemini
import random

def generate_sitemap_ultimate(client, keywords, clusters, structure, max_pages, progress_callback=None, status_callback=None, live_update_callback=None):
    """
    Génère un plan de site anti-cannibalisation avec suivi en temps réel.
    """
    prompt = """
    Crée un plan de site en {structure} avec max {max_pages} pages basé sur ces mots-clés : {', '.join(keywords[:50])}.
    - Clusters sémantiques : {clusters}.
    - 1 page = 1 mot-clé = 1 intention unique (informative, transactionnelle, navigationnelle).
    - Évite totalement la cannibalisation et le contenu dupliqué.
    - Retourne UNIQUEMENT un JSON valide sous forme : {{'Accueil': [{'title': 'titre', 'type': 'type', 'keyword': 'mot-clé', 'intent': 'intention'}]}}.
    - Pas de texte explicatif ou commentaire supplémentaire.
    """
    if status_callback:
        status_callback("Génération du plan de site avec Gemini...")
    response = generate_with_gemini(client, prompt)
    print(f"Réponse brute Gemini pour sitemap: {response}")
    try:
        sitemap = json.loads(response.strip())
        if not isinstance(sitemap, dict) or 'Accueil' not in sitemap:
            raise ValueError(f"Gemini n’a pas retourné un plan valide: {response}")
        if progress_callback:
            progress_callback(1.0)
        if status_callback:
            status_callback(f"Plan généré : {len(sitemap['Accueil'])} pages")
        if live_update_callback:
            live_update_callback(sitemap, "Gemini")
        return sitemap
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Erreur sitemap Gemini: {e}")
        # Fallback : générer un plan simple basé sur les clusters
        sitemap = {"Accueil": []}
        cluster_keys = list(clusters.keys())[:max_pages]
        for i, cluster in enumerate(cluster_keys):
            keyword = random.choice(clusters[cluster])
            sitemap["Accueil"].append({
                "title": f"{cluster.capitalize()} {i+1}",
                "type": "Article",
                "keyword": keyword,
                "intent": "Informatique" if "info" in keyword.lower() else "Transactionnelle"
            })
            if progress_callback:
                progress_callback((i + 1) / max_pages)
            if status_callback:
                status_callback(f"Fallback: {i+1}/{max_pages} pages générées")
            if live_update_callback:
                live_update_callback(sitemap, "Fallback")
        return sitemap

def render_mermaid_3d(sitemap):
    code = "graph TD\n  A[Accueil]"
    for i, page in enumerate(sitemap['Accueil']):
        code += f"\n  A --> B{i}[{page['title']} - {page['type']}<br>Mot-clé: {page['keyword']}<br>Intention: {page['intent']}]"
    return code