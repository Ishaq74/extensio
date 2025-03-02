import json
from modules.gemini import generate_with_gemini

def cluster_keywords(client, keywords):
    """
    Clusterise les mots-clés en groupes sémantiques avec un JSON valide.
    """
    prompt = f"""
    Clusterise ces mots-clés en groupes sémantiques : {', '.join(keywords[:100])}.
    - Retourne UNIQUEMENT un JSON valide sous forme de dictionnaire : {{'cluster1': ['kw1', 'kw2'], 'cluster2': ['kw3', 'kw4']}}.
    - Base-toi sur l’intention et la similarité sémantique.
    - Pas de texte explicatif ou commentaire supplémentaire.
    """
    response = generate_with_gemini(client, prompt)
    print(f"Réponse brute Gemini pour clustering: {response}")
    try:
        clusters = json.loads(response.strip())
        if not isinstance(clusters, dict):
            raise ValueError(f"Gemini n’a pas retourné un dictionnaire: {response}")
        return clusters
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Erreur clustering Gemini: {e}")
        # Fallback : clustering simple basé sur les premiers mots
        fallback_clusters = {}
        for i, kw in enumerate(keywords[:100]):
            cluster_name = f"cluster_{i // 10}"
            if cluster_name not in fallback_clusters:
                fallback_clusters[cluster_name] = []
            fallback_clusters[cluster_name].append(kw)
        return fallback_clusters