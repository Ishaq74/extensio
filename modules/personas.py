import json
import random
from modules.gemini import generate_with_gemini

def generate_personas_ultimate(client, keywords, sitemap, progress_callback=None, status_callback=None, live_update_callback=None):
    """
    Génère 5 personas détaillés basés sur les mots-clés et le sitemap, avec suivi en temps réel.
    """
    keywords_str = ', '.join(keywords[:20])
    sitemap_str = json.dumps(sitemap, ensure_ascii=False)

    prompt = f"""
    Génére EXACTEMENT 5 personas détaillés basés sur ces mots-clés : {keywords_str} et ce plan de site : {sitemap_str}.
    - Chaque persona doit inclure les clés suivantes : 'nom', 'âge', 'besoins', 'frustrations', 'comportements en ligne', 'objectifs', 'profil psychographique'.
    - Retourne UNIQUEMENT un JSON valide sous forme de liste de 5 dictionnaires, SANS AUCUN TEXTE EXPLICATIF, commentaire ou texte hors JSON.
    - Exemple attendu : [
        {{"nom": "Alice Dupont", "âge": 30, "besoins": "repas rapides bio", "frustrations": "manque de temps pour cuisiner", "comportements en ligne": "recherche recettes sur Google", "objectifs": "manger sainement en peu de temps", "profil psychographique": "pragmatique et organisée"}},
        {{"nom": "Bob Martin", "âge": 45, "besoins": "cuisine économique", "frustrations": "coût élevé des produits bio", "comportements en ligne": "cherche astuces sur Reddit", "objectifs": "réduire ses dépenses alimentaires", "profil psychographique": "économe et méthodique"}},
        {{"nom": "Clara Lefèvre", "âge": 25, "besoins": "recettes vegan rapides", "frustrations": "peu d’options variées", "comportements en ligne": "suit blogs vegan", "objectifs": "diversifier ses repas", "profil psychographique": "créative et engagée"}},
        {{"nom": "David Roux", "âge": 35, "besoins": "plats sains pour famille", "frustrations": "enfants difficiles", "comportements en ligne": " consulte forums parentaux", "objectifs": "satisfaire toute la famille", "profil psychographique": "patient et familial"}},
        {{"nom": "Emma Petit", "âge": 28, "besoins": "cuisine rapide sans gluten", "frustrations": "manque de recettes adaptées", "comportements en ligne": "cherche sur Quora", "objectifs": "améliorer sa santé", "profil psychographique": "sensible et curieuse"}}
    ]
    - Adapte les personas aux intentions du plan et aux mots-clés fournis.
    - Ne retourne RIEN d'autre que le JSON demandé.
    """

    if status_callback:
        status_callback("Génération des personas avec Gemini...")
    response = generate_with_gemini(client, prompt)
    print(f"Réponse brute Gemini pour personas: {response}")

    try:
        personas = json.loads(response.strip())
        if not isinstance(personas, list) or len(personas) != 5:
            raise ValueError(f"Gemini n’a pas retourné une liste de 5 personas valide: {response}")
        # Vérification et correction des clés manquantes
        required_keys = ['nom', 'âge', 'besoins', 'frustrations', 'comportements en ligne', 'objectifs', 'profil psychographique']
        for i, persona in enumerate(personas):
            for key in required_keys:
                if key not in persona or not persona[key]:
                    persona[key] = f"{key.capitalize()} {i+1}" if key != 'âge' else random.randint(20, 60)
            if progress_callback:
                progress_callback((i + 1) / 5)
            if status_callback:
                status_callback(f"Persona {i+1}/5 généré")
            if live_update_callback:
                live_update_callback(personas[:i+1], "Gemini")
        return personas
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Erreur personas Gemini: {e}")
        # Fallback : générer des personas basés sur mots-clés et sitemap
        personas = []
        keyword_sample = random.sample(keywords, min(5, len(keywords)))
        for i in range(5):
            keyword = keyword_sample[i % len(keyword_sample)]
            persona = {
                "nom": f"Persona {i+1}",
                "âge": random.randint(20, 60),
                "besoins": f"Optimiser {keyword}",
                "frustrations": f"Difficulté avec {keyword}",
                "comportements en ligne": f"Recherche {keyword} en ligne",
                "objectifs": f"Maîtriser {keyword}",
                "profil psychographique": random.choice(["Pragmatique", "Créatif", "Engagé", "Familial"])
            }
            personas.append(persona)
            if progress_callback:
                progress_callback((i + 1) / 5)
            if status_callback:
                status_callback(f"Fallback: Persona {i+1}/5 généré")
            if live_update_callback:
                live_update_callback(personas[:i+1], "Fallback")
        return personas