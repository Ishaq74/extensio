def validate_keywords(keywords, min_count=500):
    return len(keywords) >= min_count and all(isinstance(k, str) and k.strip() for k in keywords)

def validate_sitemap(sitemap, keywords):
    keywords_used = {page['keyword'] for page in sitemap['Accueil']}
    return len(keywords_used) == len(sitemap['Accueil']) and all(kw in keywords for kw in keywords_used)

def validate_content(content_table):
    titles = [row['Titre H1 Page'] for row in content_table]
    keywords = [row['Mot-clé Principal'] for row in content_table]
    return len(titles) == len(set(titles)) and len(keywords) == len(set(keywords))