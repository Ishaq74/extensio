import requests
from bs4 import BeautifulSoup
import json
import random
from modules.gemini import generate_with_gemini
# import tweepy  Pour Twitter (nécessite une clé API)
import os

def scrape_keywords_ultimate(gemini_client, keywords, sources, target_count=1000, min_volume=1000, max_competition=0.5, progress_callback=None, status_callback=None, live_update_callback=None):
    all_keywords = set()
    source_counts = {"Google Suggest": 0, "People Also Ask": 0, "Twitter": 0, "Reddit": 0, "Quora": 0, "Gemini": 0, "Fallback": 0}
    headers = {"User-Agent": "Mozilla/5.0"}
    valid_variations = ["facile", "sain", "rapide", "économique", "vegan", "sans gluten", "léger", "gourmand", "original", "saison", "express", "débutant"]

    # Étape 1 : Scraping initial
    if status_callback:
        status_callback("Scraping initial des sources...")
    for keyword in keywords:
        if "Google Suggest" in sources:
            url = f"http://suggestqueries.google.com/complete/search?client=firefox&q={keyword}"
            try:
                suggestions = requests.get(url, timeout=5).json()[1]
                new_suggestions = [s for s in suggestions if s not in all_keywords]
                all_keywords.update(new_suggestions)
                source_counts["Google Suggest"] += len(new_suggestions)
                if live_update_callback:
                    live_update_callback(list(all_keywords), source_counts)
            except Exception as e:
                print(f"Erreur Google Suggest pour {keyword}: {e}")

        if "People Also Ask" in sources:
            url = f"https://www.google.com/search?q={keyword}"
            try:
                soup = BeautifulSoup(requests.get(url, timeout=5, headers=headers).text, 'html.parser')
                paa_questions = [q.text for q in soup.select(".related-question-pair")[:50]]
                new_questions = [q for q in paa_questions if q not in all_keywords]
                all_keywords.update(new_questions)
                source_counts["People Also Ask"] += len(new_questions)
                if live_update_callback:
                    live_update_callback(list(all_keywords), source_counts)
            except Exception as e:
                print(f"Erreur PAA pour {keyword}: {e}")

        # if "Twitter" in sources:
            # Nécessite une clé API Twitter (à configurer dans secrets.toml)
            # try:
            #     # Authentification avec les clés API Twitter
            #     auth = tweepy.OAuthHandler(st.secrets["TWITTER_API_KEY"], st.secrets["TWITTER_API_SECRET"])
            #     auth.set_access_token(os.getenv("TWITTER_ACCESS_TOKEN"), os.getenv("TWITTER_ACCESS_TOKEN_SECRET"))
            #     api = tweepy.API(auth)
            
            #     # Recherche de tweets contenant le mot-clé
            #     tweets = api.search_tweets(q=keyword, count=50, lang="fr")
            
            #     # Extraction des mots-clés à partir des tweets
            #     twitter_keywords = [tweet.text.split()[0] + " " + tweet.text.split()[1] for tweet in tweets if len(tweet.text.split()) > 1]
            #     new_twitter = [kw for kw in twitter_keywords if kw not in all_keywords]
            
            #     # Mise à jour des mots-clés et des comptes sources
            #     all_keywords.update(new_twitter)
            #     source_counts["Twitter"] += len(new_twitter)
            
            #     # Mise à jour en temps réel si le callback est défini
            #     if live_update_callback:
            #         live_update_callback(list(all_keywords), source_counts)
            # except Exception as e:
            #     print(f"Erreur Twitter pour {keyword}: {e}")
        if "Reddit" in sources:
            url = f"https://www.reddit.com/r/all/search?q={keyword}&restrict_sr=off&sort=relevance&t=all"
            try:
                soup = BeautifulSoup(requests.get(url, timeout=5, headers=headers).text, 'html.parser')
                reddit_titles = [h3.text.strip() for h3 in soup.select("h3")[:20]]
                new_reddit = [title.split()[0] + " " + title.split()[1] for title in reddit_titles if len(title.split()) > 1 and title not in all_keywords]
                all_keywords.update(new_reddit)
                source_counts["Reddit"] += len(new_reddit)
                if live_update_callback:
                    live_update_callback(list(all_keywords), source_counts)
            except Exception as e:
                print(f"Erreur Reddit pour {keyword}: {e}")

        if "Quora" in sources:
            url = f"https://www.quora.com/search?q={keyword}"
            try:
                soup = BeautifulSoup(requests.get(url, timeout=5, headers=headers).text, 'html.parser')
                quora_questions = [q.text.strip() for q in soup.select(".q-text")[:20]]
                new_quora = [q.split()[0] + " " + q.split()[1] for q in quora_questions if len(q.split()) > 1 and q not in all_keywords]
                all_keywords.update(new_quora)
                source_counts["Quora"] += len(new_quora)
                if live_update_callback:
                    live_update_callback(list(all_keywords), source_counts)
            except Exception as e:
                print(f"Erreur Quora pour {keyword}: {e}")

    scraped_keywords = list(all_keywords)
    scraped_count = len(scraped_keywords)
    if progress_callback:
        progress_callback(min(1.0, scraped_count / target_count))
    if status_callback:
        status_callback(f"Scraping terminé : {scraped_count}/{target_count} mots-clés")

    # Étape 2 : Boucle Gemini supervisée
    remaining_count = target_count - scraped_count
    gemini_keywords = set()
    batch_size = min(200, remaining_count)
    attempts = 0
    max_attempts = 20

    if remaining_count > 0:
        if status_callback:
            status_callback(f"Génération Gemini : {remaining_count} mots-clés restants...")
        while len(gemini_keywords) < remaining_count and attempts < max_attempts:
            prompt = f"""
            Génére EXACTEMENT {batch_size} mots-clés uniques et pertinents basés sur : {', '.join(keywords + scraped_keywords[:50])}.
            - Volume estimé > {min_volume}, concurrence < {max_competition}.
            - Inclut des mots-clés longue traîne et à haute intention (informative, transactionnelle, navigationnelle).
            - Retourne UNIQUEMENT un JSON valide sous forme de liste de chaînes, sans texte explicatif ou commentaire.
            - Exemple attendu : ["recettes bio rapides au four", "cuisine saine express", "plats bio légers vegan"]
            - Évite les doublons avec : {', '.join(list(all_keywords)[:50])}.
            - Ne génère pas de mots-clés absurdes ou hors sujet.
            """
            gemini_response = generate_with_gemini(gemini_client, prompt)
            print(f"Réponse brute Gemini (tentative {attempts}): {gemini_response}")
            try:
                batch_keywords = json.loads(gemini_response.strip())
                if not isinstance(batch_keywords, list) or len(batch_keywords) == 0:
                    raise ValueError(f"Gemini n’a pas retourné une liste valide: {gemini_response}")
                new_keywords = [kw.strip() for kw in batch_keywords if kw.strip() and kw not in all_keywords and len(kw.split()) > 1]
                gemini_keywords.update(new_keywords)
                all_keywords.update(new_keywords)
                source_counts["Gemini"] += len(new_keywords)
                if progress_callback:
                    progress_callback(min(1.0, len(all_keywords) / target_count))
                if status_callback:
                    status_callback(f"Gemini: {len(gemini_keywords)}/{remaining_count} générés (tentative {attempts + 1})")
                if live_update_callback:
                    live_update_callback(list(all_keywords), source_counts)
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Erreur Gemini (tentative {attempts}): {e}")
                attempts += 1

    # Étape 3 : Compléter avec fallback intelligent
    final_count = len(all_keywords)
    if final_count < target_count:
        if status_callback:
            status_callback(f"Complétion avec fallback intelligent pour {target_count - final_count} mots-clés...")
        remaining = target_count - final_count
        base_words = scraped_keywords + keywords
        fallback_keywords = [f"{random.choice(base_words)} {random.choice(valid_variations)}" for _ in range(remaining * 2)]
        new_fallbacks = [kw for kw in fallback_keywords if kw not in all_keywords][:remaining]
        all_keywords.update(new_fallbacks)
        source_counts["Fallback"] += len(new_fallbacks)
        if progress_callback:
            progress_callback(1.0)
        if status_callback:
            status_callback(f"Fallback ajouté : {len(new_fallbacks)} mots-clés")
        if live_update_callback:
            live_update_callback(list(all_keywords), source_counts)

    final_keywords = list(all_keywords)[:target_count]
    if len(final_keywords) != target_count:
        print(f"Erreur critique : {len(final_keywords)} mots-clés générés au lieu de {target_count}")
    else:
        print(f"Succès : {len(final_keywords)} mots-clés générés comme demandé")
    if status_callback:
        status_callback(f"Terminé : {len(final_keywords)}/{target_count} mots-clés générés")
    if live_update_callback:
        live_update_callback(final_keywords, source_counts)
    return final_keywords, source_counts