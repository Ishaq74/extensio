import requests

def init_gemini(api_key):
    return {"api_key": api_key, "url": "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent"}

def check_gemini_status(client):
    try:
        response = requests.post(f"{client['url']}?key={client['api_key']}", json={"contents": [{"parts": [{"text": "Ping"}]}]})
        return response.status_code == 200
    except:
        return False

def generate_with_gemini(client, prompt):
    headers = {"Content-Type": "application/json"}
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    response = requests.post(f"{client['url']}?key={client['api_key']}", json=data, headers=headers)
    if response.status_code == 200:
        return response.json()['candidates'][0]['content']['parts'][0]['text']
    return "Erreur Gemini"

def suggest_improvements(client, context):
    prompt = f"Analyse ce contexte : {context}. Propose 5 améliorations précises, créatives et détaillées."
    return generate_with_gemini(client, prompt)