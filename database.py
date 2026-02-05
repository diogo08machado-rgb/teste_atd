import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime, timedelta
import os
import json

# Configuração do Firebase
firebase_config = {
  "apiKey": "AIzaSyCd1w3o9g_Kg740MZLo2kKq7WwsrnzMeZI",
  "authDomain": "teste-atd.firebaseapp.com",
  "databaseURL": "https://teste-atd-default-rtdb.firebaseio.com",
  "projectId": "teste-atd",
  "storageBucket": "teste-atd.firebasestorage.app",
  "messagingSenderId": "5130161148",
  "appId": "1:5130161148:web:151e063a742235449e0079"
}

# Inicialização do Firebase Admin SDK
if not firebase_admin._apps:
    firebase_cred_json = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON")
    if firebase_cred_json:
        try:
            # Tenta carregar como JSON direto (caso o segredo seja o conteúdo do arquivo)
            cred_dict = json.loads(firebase_cred_json)
            cred = credentials.Certificate(cred_dict)
        except json.JSONDecodeError:
            # Caso o segredo seja um caminho de arquivo (improvável no Replit mas por segurança)
            cred = credentials.Certificate(firebase_cred_json)
            
        firebase_admin.initialize_app(cred, {
            'databaseURL': firebase_config['databaseURL']
        })
    else:
        # Fallback local para desenvolvimento inicial se necessário
        # Mas o usuário disse que já criou a chave.
        raise ValueError("FIREBASE_SERVICE_ACCOUNT_JSON não configurado nos segredos.")

def init_db():
    pass

def save_feedback(satisfacao):
    now = datetime.now()
    data = now.strftime("%Y-%m-%d")
    hora = now.strftime("%H:%M")
    dia_semana = now.strftime("%A")
    
    ref = db.reference('feedback')
    new_ref = ref.push()
    new_ref.set({
        'id': new_ref.key,
        'grau_satisfacao': satisfacao,
        'data': data,
        'hora': hora,
        'dia_semana': dia_semana,
        'timestamp': datetime.now().timestamp()
    })

def get_all_feedback():
    ref = db.reference('feedback')
    data = ref.get()
    if not data:
        return []
    
    feedbacks = []
    if isinstance(data, dict):
        for key, val in data.items():
            feedbacks.append(val)
    elif isinstance(data, list):
        for val in data:
            if val: feedbacks.append(val)
    
    feedbacks.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
    return feedbacks

def get_stats():
    feedbacks = get_all_feedback()
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    count_today = 0
    count_yesterday = 0
    satisfaction_counts = {"Muito Satisfeito": 0, "Satisfeito": 0, "Insatisfeito": 0}
    
    for f in feedbacks:
        if f['data'] == today:
            count_today += 1
        elif f['data'] == yesterday:
            count_yesterday += 1
            
        sat = f['grau_satisfacao']
        if sat in satisfaction_counts:
            satisfaction_counts[sat] += 1
            
    return {
        "count_today": count_today,
        "count_yesterday": count_yesterday,
        "satisfaction_counts": satisfaction_counts
    }

def get_stats_for_day(date):
    feedbacks = get_all_feedback()
    result = {"Muito Satisfeito": 0, "Satisfeito": 0, "Insatisfeito": 0}
    for f in feedbacks:
        if f['data'] == date:
            sat = f['grau_satisfacao']
            if sat in result:
                result[sat] += 1
    return result
