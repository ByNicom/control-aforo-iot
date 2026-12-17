import socket
import requests

# CONFIGURACIÓN: Ajusta HOST a la IP de tu PC (192.168.1.87)
HOST = '192.168.1.87' 
PORT = 9011 
FLASK_URL = "http://127.0.0.1:5000/update"

print(f"--- BRIDGE ACTIVO ---")
print(f"Escuchando en: {HOST}:{PORT}")
print(f"Redirigiendo a: {FLASK_URL}")
print("Esperando datos del ESP-01...\n")

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((HOST, PORT))
s.listen(1)

while True:
    try:
        conn, addr = s.accept()
        data = conn.recv(1024).decode('utf-8', errors='ignore')
        
        if "aforo=" in data:
            try:
                # Extraer valor numérico
                val = data.split("aforo=")[1].split(" ")[0].split("\r")[0].split("\n")[0]
                
                # Enviar a Flask
                response = requests.get(f"{FLASK_URL}?aforo={val}", timeout=2)
                
                # AVISO EN CONSOLA
                if response.status_code == 200:
                    print(f"✅ ÉXITO: Recibido {val} desde {addr[0]} | App Flask actualizada.")
                else:
                    print(f"⚠️ AVISO: La App respondió con código {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Error procesando el dato: {e}")
        
        conn.close()
    except KeyboardInterrupt:
        print("\nBridge detenido.")
        break
    except Exception as e:
        print(f"Error general en el Bridge: {e}")