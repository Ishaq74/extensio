import json
import random
from modules.gemini import generate_with_gemini

def build_content_table_ultimate(client, sitemap, personas, design, progress_callback=None, status_callback=None, live_update_callback=None):
    """
    Génère un tableau de contenu ultime basé sur le sitemap, les personas et le design, avec suivi en temps réel.
    """
    sitemap_str = json.dumps(sitemap, ensure_ascii=False)
    personas_str = json.dumps(personas, ensure_ascii=False)
    design_str = json.dumps(design, ensure_ascii=False)

    prompt = f"""
    Génére un tableau de contenu basé sur ce plan de site : {sitemap_str}, ces personas : {personas_str}, et ce design : {design_str}.
    - Crée une liste de dictionnaires où chaque dictionnaire représente une ligne avec ces clés :
      - 'titre' (basé sur le sitemap),
      - 'type' (ex. Article, Page),
      - 'mot-clé' (lié au sitemap),
      - 'intention' (ex. Informatique, Transactionnelle),
      - 'persona' (nom du persona ciblé),
      - 'besoin' (besoin du persona),
      - 'style' (basé sur le design),
      - 'cta' (appel à l’action adapté).
    - Génère autant de lignes qu’il y a de pages dans le sitemap (max {len(sitemap['Accueil'])}).
    - Retourne UNIQUEMENT un JSON valide sous forme de liste de dictionnaires, SANS AUCUN TEXTE EXPLICATIF, commentaire ou texte hors JSON.
    - Exemple attendu : [
        {{"titre": "Recettes Bio Rapides", "type": "Article", "mot-clé": "recettes bio rapide", "intention": "Informatique", "persona": "Alice Dupont", "besoin": "repas rapides bio", "style": "Futuriste", "cta": "Découvrir les recettes"}},
        ...
    ]
    - Adapte chaque ligne aux données fournies.
    - Ne retourne RIEN d'autre que le JSON demandé.
    """

    if status_callback:
        status_callback("Génération du tableau de contenu avec Gemini...")
    response = generate_with_gemini(client, prompt)
    print(f"Réponse brute Gemini pour contenu: {response}")

    try:
        content_table = json.loads(response.strip())
        if not isinstance(content_table, list) or len(content_table) == 0:
            raise ValueError(f"Gemini n’a pas retourné un tableau valide: {response}")
        # Vérification et correction des clés manquantes
        required_keys = ['titre', 'type', 'mot-clé', 'intention', 'persona', 'besoin', 'style', 'cta']
        for i, row in enumerate(content_table):
            for key in required_keys:
                if key not in row or not row[key]:
                    if key == 'titre':
                        row[key] = row.get(key, sitemap['Accueil'][i % len(sitemap['Accueil'])]['title'] if i < len(sitemap['Accueil']) else f"Titre {i+1}")
                    elif key == 'type':
                        row[key] = row.get(key, 'Article')
                    elif key == 'mot-clé':
                        row[key] = row.get(key, sitemap['Accueil'][i % len(sitemap['Accueil'])]['keyword'] if i < len(sitemap['Accueil']) else f"Mot-clé {i+1}")
                    elif key == 'intention':
                        row[key] = row.get(key, 'Transactionnelle')
                    elif key == 'persona':
                        row[key] = row.get(key, personas[i % len(personas)]['nom'] if personas else f"Persona {i+1}")
                    elif key == 'besoin':
                        row[key] = row.get(key, personas[i % len(personas)]['besoins'] if personas else f"Besoins {i+1}")
                    elif key == 'style':
                        row[key] = row.get(key, list(design.values())[0][0] if design else "Futuriste")
                    elif key == 'cta':
                        row[key] = row.get(key, "En savoir plus")
            if progress_callback:
                progress_callback((i + 1) / len(sitemap['Accueil']))
            if status_callback:
                status_callback(f"Ligne {i+1}/{len(sitemap['Accueil'])} générée")
            if live_update_callback:
                live_update_callback(content_table[:i+1], "Gemini")
        return content_table
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Erreur contenu Gemini: {e}")
        # Fallback : générer un tableau basé sur sitemap, personas, et design
        content_table = []
        for i, page in enumerate(sitemap['Accueil']):
            persona = personas[i % len(personas)] if personas else {"nom": f"Persona {i+1}", "besoins": "Generic"}
            content_table.append({
                "titre": page.get('title', f"Titre {i+1}"),
                "type": page.get('type', 'Article'),
                "mot-clé": page.get('keyword', f"Mot-clé {i+1}"),
                "intention": page.get('intent', 'Transactionnelle'),
                "persona": persona.get('nom', f"Persona {i+1}"),
                "besoin": persona.get('besoins', f"Besoins {i+1}"),
                "style": design.get('palette de couleurs', ['Futuriste'])[0] if design else "Futuriste",
                "cta": "Découvrir maintenant"
            })
            if progress_callback:
                progress_callback((i + 1) / len(sitemap['Accueil']))
            if status_callback:
                status_callback(f"Fallback: Ligne {i+1}/{len(sitemap['Accueil'])} générée")
            if live_update_callback:
                live_update_callback(content_table[:i+1], "Fallback")
        return content_table

def render_mermaid_content(content_table):
    """
    Génère un code Mermaid pour visualiser le tableau de contenu.
    """
    code = "graph TD;\n  A[Contenu]"
    for i, row in enumerate(content_table):
        title = row.get('titre', 'N/A').replace('[', '').replace(']', '').replace('<', '').replace('>', '')
        keyword = row.get('mot-clé', 'N/A').replace('[', '').replace(']', '').replace('<', '').replace('>', '')
        persona = row.get('persona', 'N/A').replace('[', '').replace(']', '').replace('<', '').replace('>', '')
        code += f"\n  A --> B{i}[{title}<br>Mot-clé: {keyword}<br>Persona: {persona}]"
    print(f"Code Mermaid pour contenu: {code}")
    return code