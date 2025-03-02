import json
import random
from modules.gemini import generate_with_gemini

def define_design_identity_ultimate(client, keywords, sitemap, style, progress_callback=None, status_callback=None, live_update_callback=None):
    """
    Définit une identité design basée sur les mots-clés, le sitemap et le style, avec suivi en temps réel.
    """
    keywords_str = ', '.join(keywords[:20])
    sitemap_str = json.dumps(sitemap, ensure_ascii=False)

    prompt = f"""
    Propose une identité design pour un site basé sur ces mots-clés : {keywords_str} et ce plan de site : {sitemap_str}.
    - Style préféré : {style}.
    - Inclut : 'palette de couleurs' (codes hex), 'typographie' (polices spécifiques), 'éléments UI' (boutons, menus, etc.).
    - Retourne UNIQUEMENT un JSON valide sous forme de dictionnaire, SANS AUCUN TEXTE EXPLICATIF, commentaire ou texte hors JSON.
    - Exemple attendu : {{
        "palette de couleurs": ["#FF5733", "#1E2A78", "#E0E1DD"],
        "typographie": ["Roboto", "Open Sans"],
        "éléments UI": {{"boutons": "arrondis avec dégradé", "menus": "minimalistes avec hover"}}
    }}
    - Adapte le design aux mots-clés et au plan fournis.
    - Ne retourne RIEN d'autre que le JSON demandé.
    """

    if status_callback:
        status_callback("Génération de l’identité design avec Gemini...")
    response = generate_with_gemini(client, prompt)
    print(f"Réponse brute Gemini pour design: {response}")

    try:
        design = json.loads(response.strip())
        if not isinstance(design, dict) or 'palette de couleurs' not in design or 'typographie' not in design or 'éléments UI' not in design:
            raise ValueError(f"Gemini n’a pas retourné un design valide: {response}")
        # Vérification et correction des clés manquantes
        design['palette de couleurs'] = design.get('palette de couleurs', ["#FF5733", "#1E2A78", "#E0E1DD"])
        design['typographie'] = design.get('typographie', ["Roboto", "Open Sans"])
        design['éléments UI'] = design.get('éléments UI', {"boutons": "arrondis", "menus": "minimalistes"})
        if progress_callback:
            progress_callback(1.0)
        if status_callback:
            status_callback("Design généré avec succès")
        if live_update_callback:
            live_update_callback([design], "Gemini")
        return design
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Erreur design Gemini: {e}")
        # Fallback : générer un design basé sur le style
        design = {
            "palette de couleurs": ["#FF5733", "#1E2A78", "#E0E1DD"] if style != "Chaleureux" else ["#F4A261", "#E76F51", "#2A9D8F"],
            "typographie": ["Roboto", "Open Sans"] if style != "Futuriste" else ["Orbitron", "Exo"],
            "éléments UI": {
                "boutons": f"{style.lower()} avec dégradé",
                "menus": f"{style.lower()} avec animation"
            }
        }
        if progress_callback:
            progress_callback(1.0)
        if status_callback:
            status_callback("Fallback: Design généré par défaut")
        if live_update_callback:
            live_update_callback([design], "Fallback")
        return design