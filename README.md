# GLPI Phone Import Script

Este script Python permite importar telefones, portas de rede e endereços IP para o GLPI a partir de um arquivo CSV.

---

## Pré-requisitos

- Python 3.8+  
- Bibliotecas: `requests`, `python-dotenv`  
- Um arquivo `.env` com as seguintes variáveis:


- Arquivo CSV chamado `phone-table.csv` com as colunas:
  - `RAMAL` → nome do telefone
  - `MAC` → endereço MAC
  - `CD_LOCALIDADES` → local do telefone
  - `SETOR` → descrição da localização
  - `IP` → endereço IP do telefone

---

## Principais funções

1. **`get_session_token()`**  
   - Faz login na API do GLPI e retorna um token de sessão válido para usar nas requisições.

2. **`find_locate(location_id, session_token)`**  
   - Busca o ID da localização no GLPI a partir do código fornecido no CSV.

3. **`create_phone(name, mac, location, desc_loc, session_token)`**  
   - Cria um telefone no GLPI com nome, MAC, localização e descrição.  
   - Retorna o ID do telefone criado.

4. **`criar_porta_rede(phone_id, mac_address, session_token)`**  
   - Cria uma porta de rede associada ao telefone.  
   - Retorna o ID da porta.

5. **`criar_endereco_ip(port_id, ip_address, session_token)`**  
   - Cria um endereço IP associado à porta de rede.

---

## Como rodar

1. Instale as dependências:

```bash
pip install -r requirements.txt

