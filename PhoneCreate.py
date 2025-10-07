import csv
import requests
import subprocess
import json
from dotenv import load_dotenv
import os

load_dotenv()

GLPI_URL = os.getenv('GLPI_URL')
APP_TOKEN = os.getenv('APP_TOKEN')
USER_TOKEN = os.getenv('USER_TOKEN')


def get_session_token():

    cmd = [
        "curl",
        "-s", 
        "-X", "POST",
        GLPI_URL + "initSession",
        "-H", "Content-Type: application/json",
        "-H", f"Authorization: user_token {USER_TOKEN}" ,
        "-H", f"App-Token: {APP_TOKEN}",
        
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("Erro ao executar curl:", result.stderr)
        return None

    try:
        data = json.loads(result.stdout)
        print(data)
        session_token = data.get('session_token')
        print("Token de sessão obtido:", session_token)
        
        return session_token
    
    except json.JSONDecodeError:
        print("Erro ao decodificar JSON:", result.stdout)
        return None

def create_phone(name, mac, location, desc_loc,  session_token):

    url = f"{GLPI_URL}/Phone"

    headers = {
    "App-Token": APP_TOKEN,
    "Session-Token": session_token,
    "Content-Type": "application/json"

    }

    data = {
        "input": {
            "name": name,
            "serial": mac,
            "locations_id": location,
            "comment": desc_loc,
        }
    }

    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 201:
        response_data = response.json()
        new_phone_id = response_data.get('id')
        print(f"Telefone {name} criado com sucesso!")
        return new_phone_id
        
    else:
        print(f"Erro ao criar {name}: {response.text}")

def find_locate(location_id, session_token):

    url = f"{GLPI_URL}/Location"

    headers = {
        "App-Token": APP_TOKEN,
        "Session-Token": session_token,
        "Content-Type": "application/json"
    }

    params = {
        "range": "0-999",
        "criteria[0][field]": 6,
        "criteria[0][searchtype]": "equals",
        "criteria[0][value]": location_id
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        results = response.json()
        for loc in results:
            if loc.get('room') == location_id:
                return loc['id']
        
    return None
     
def criar_porta_rede(phone_id, mac_address, session_token):

    url = f"{GLPI_URL}/NetworkPort"
    headers = {
        "App-Token": APP_TOKEN,
        "Session-Token": session_token,
        "Content-Type": "application/json"
    }

    data = {
        "input": {
            "itemtype": "Phone", 
            "items_id": phone_id, 
            "mac": mac_address, 
            "networkporttypes_id": 1, 
            "name": f"Eth - {mac_address}" 
            
        }
    }
    
    response = requests.post(url, json=data, headers=headers)

    if response.status_code == 201:
        return response.json().get('id')
    else:
        print(f"Erro ao criar Porta de Rede para Telefone ID {phone_id}: {response.text}")
        return None



def criar_endereco_ip(port_id, ip_address, session_token):

    url = f"{GLPI_URL}/IPAddress"
    headers = {
        "App-Token": APP_TOKEN,
        "Session-Token": session_token,
        "Content-Type": "application/json"
    }
    
    data = {
        "input": {
            "name": ip_address, 
            "itemtype": "NetworkPort", 
            "items_id": port_id, 
            "ip": ip_address,
            "fqdn": ip_address,     
            "ipaddresses": [ip_address],
     
        }
    }
    
    response = requests.post(url, json=data, headers=headers)
    
    if response.status_code == 201:
        return response.json().get('id')
    else:
        print(f"Erro ao criar Endereço IP {ip_address}: {response.text}")
        return None




token = get_session_token()    
        




with open("phone-table.csv", newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        loc = find_locate(row['CD_LOCALIDADES'], token)
        phone_id = create_phone(
            name=row['RAMAL'],
            mac=row['MAC'],
            location=loc,
            desc_loc=row['SETOR'],
            session_token=token)

        port_id = criar_porta_rede(phone_id, row['MAC'], token)
        criar_endereco_ip(port_id, row['IP'],token)
