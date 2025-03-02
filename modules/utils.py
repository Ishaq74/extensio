import pandas as pd

def save_to_csv(filename, df):
    df.to_csv(filename, index=False)

def save_to_json(filename, data):
    import json
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)