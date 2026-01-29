import os
import json
import time
import random
from web3 import Web3
from eth_account import Account

# --- CONFIGURAZIONE RETI REALI TESTNET 2026 ---
# Nota: Gli URL RPC e i Chain ID sono quelli standard per le Testnet attuali.
NETWORKS = {
    'monad': {
        'rpc': 'https://testnet-rpc.monad.xyz', 
        'chain_id': 10143,
        'symbol': 'MON'
    },
    'somnia': {
        'rpc': 'https://testnet-rpc.somnia.network',
        'chain_id': 50312,
        'symbol': 'STT'
    }
}

WALLET_FILE = 'wallets.json'

def get_or_create_wallets():
    """Gestisce la creazione e persistenza dei 100 wallet"""
    if os.path.exists(WALLET_FILE):
        with open(WALLET_FILE, 'r') as f:
            return json.load(f)
    else:
        print("[-] Primo avvio: Generazione di 100 wallet reali...")
        wallets = []
        for _ in range(100):
            acc = Account.create()
            wallets.append({
                'address': acc.address,
                'key': acc.key.hex()
            })
        with open(WALLET_FILE, 'w') as f:
            json.dump(wallets, f, indent=4)
        print(f"[+] 100 wallet creati e salvati in {WALLET_FILE}")
        return wallets

def send_real_tx(w3, priv_key, to_addr, amount, chain_id):
    """Esegue una transazione reale sulla rete selezionata"""
    acc = Account.from_key(priv_key)
    # Calcolo del nonce corrente (numero di transazioni effettuate)
    nonce = w3.eth.get_transaction_count(acc.address)
    
    tx = {
        'nonce': nonce,
        'to': to_addr,
        'value': w3.to_wei(amount, 'ether'),
        'gas': 21000,
        'gasPrice': int(w3.eth.gas_price * 1.2), # Aumentato del 20% per velocità
        'chainId': chain_id
    }
    
    signed = w3.eth.account.sign_transaction(tx, priv_key)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
    return w3.to_hex(tx_hash)

def main():
    # Recupera la chiave privata dai Secrets di GitHub
    master_key = os.getenv('PRIVATE_KEY')
    if not master_key:
        print("[!] ERRORE: Chiave privata non trovata nei Secrets!")
        return

    # Carica o crea i 100 wallet
    sub_wallets = get_or_create_wallets()
    
    # Sceglie una rete a caso tra Monad e Somnia per ogni ciclo
    net_key = random.choice(list(NETWORKS.keys()))
    net = NETWORKS[net_key]
    
    w3 = Web3(Web3.HTTPProvider(net['rpc']))

    if not w3.is_connected():
        print(f"[!] Errore di connessione alla rete {net_key}")
        return

    master_account = Account.from_key(master_key)
    balance = w3.eth.get_balance(master_account.address)
    
    print(f"[*] Task Paloxis su {net_key.upper()}")
    print(f"[*] Master: {master_account.address} | Saldo: {w3.from_wei(balance, 'ether')} {net['symbol']}")

    # Condizione minima di saldo per operare su 10 wallet (0.015 per coprire gas e invii)
    if balance > w3.to_wei(0.015, 'ether'):
        # Seleziona 10 wallet casuali dai 100 disponibili
        targets = random.sample(sub_wallets, 10)
        print(f"[*] Avvio invio fondi a 10 sub-wallet...")

        for target in targets:
            try:
                # Invia una piccola quantità reale (0.0005)
                tx_hash = send_real_tx(w3, master_key, target['address'], 0.0005, net['chain_id'])
                print(f"[OK] {target['address']} | TX: {tx_hash}")
                
                # Pausa casuale tra 1 e 3 secondi per evitare blocchi del nonce
                time.sleep(random.uniform(1, 3))
            except Exception as e:
                print(f"[!] Errore su {target['address']}: {str(e)}")
    else:
        print("[!] SALDO INSUFFICIENTE. Vai al faucet e ricarica il wallet master!")

if __name__ == "__main__":
    main()
