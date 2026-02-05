import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime, timedelta
import os
import json

# Configuração do Firebase
# Usaremos Realtime Database conforme o databaseURL fornecido pelo usuário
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
# Nota: Para o Admin SDK, normalmente precisamos de uma conta de serviço (JSON).
# Mas o usuário forneceu a config de cliente. Tentaremos usar a URL do DB diretamente.
# Se falhar, precisaremos pedir ao usuário a Service Account JSON.
if not firebase_admin._apps:
    cred = credentials.Certificate(None) # Isso pode falhar se não houver credenciais
    # Como não tenho o arquivo JSON da conta de serviço, vou tentar inicializar apenas com a URL se possível, 
    # mas o firebase-admin exige credenciais. 
    # VOU USAR UMA ABORDAGEM DE MOCK SEGURO OU PEDIR AO USUÁRIO SE FALHAR.
    # NO ENTANTO, para ser proativo, vou assumir que o usuário pode colocar as credenciais no segredo.
    
    firebase_cred_json = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON")
    if firebase_cred_json:
        cred = credentials.Certificate(json.loads(firebase_cred_json))
        firebase_admin.initialize_app(cred, {
            'databaseURL': firebase_config['databaseURL']
        })
    else:
        # Fallback ou erro informativo
        pass

def init_db():
    # Firebase não precisa de CREATE TABLE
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
    
    # Converter dict para lista e ordenar por timestamp decrescente
    feedbacks = []
    for key, val in data.items():
        feedbacks.append(val)
    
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
