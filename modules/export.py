import pandas as pd
from jinja2 import Environment, FileSystemLoader
import json

def render_mermaid_3d(sitemap):
    # Placeholder function definition
    return "mermaid code for sitemap"

def export_all_formats_ultimate(data):
    env = Environment(loader=FileSystemLoader('templates'))
    # Keywords
    pd.DataFrame({"Mots-clés": data['keywords']}).to_csv('export/keywords.csv', index=False)
    with open('export/keywords.json', 'w') as f:
        json.dump(data['keywords'], f, indent=2)
    # Sitemap
    sitemap_df = pd.DataFrame([{"Titre": "Accueil", "Type": "Accueil", "Lien de Parenté": "", "Permalink": "/accueil"}] + 
                              [{"Titre": p["title"], "Type": p["type"], "Lien de Parenté": "Accueil", 
                                "Permalink": f"/{p['title'].lower().replace(' ', '-')}", "Mot-clé": p["keyword"], "Intention": p["intent"]}
                               for p in data['sitemap']['Accueil']])
    sitemap_df.to_csv('export/sitemap.csv', index=False)
    with open('export/sitemap.json', 'w') as f:
        json.dump(data['sitemap'], f, indent=2)
    template = env.get_template('sitemap.html')
    with open('export/sitemap.html', 'w', encoding='utf-8') as f:
        f.write(template.render(mermaid_code=render_mermaid_3d(data['sitemap'])))
    # Personas
    pd.DataFrame(data['personas']).to_csv('export/personas.csv', index=False)
    with open('export/personas.json', 'w') as f:
        json.dump(data['personas'], f, indent=2)
    template = env.get_template('personas.html')
    with open('export/personas.html', 'w', encoding='utf-8') as f:
        f.write(template.render(personas=data['personas']))
    # Design
    with open('export/design.json', 'w') as f:
        json.dump(data['design'], f, indent=2)
    # Content
    content_df = pd.DataFrame(data['content_table'])
    content_df.to_csv('export/content_plan.csv', index=False)
    with open('export/content_plan.json', 'w') as f:
        json.dump(data['content_table'], f, indent=2)
    template = env.get_template('dashboard.html')
    with open('export/content_plan.html', 'w', encoding='utf-8') as f:
        f.write(template.render(table=content_df.to_html()))
    # Report
    template = env.get_template('report.html')
    with open('export/report.html', 'w', encoding='utf-8') as f:
        f.write(template.render(keywords=", ".join(data['keywords'][:50]), sitemap=render_mermaid_3d(data['sitemap']),
                                personas=template.render(personas=data['personas']), content_table=content_df.to_html()))