import socket
import threading
import json

class Server:
    def __init__(self, host="0.0.0.0", port=5555):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind((host, port))
        self.server.listen()
        self.clients = {} # id -> conn
        self.current_id = 0
        print(f"Serveur lancé sur {host}:{port}")

    def broadcast(self, message, exclude_id=None):
        data = (json.dumps(message) + "\n").encode()
        for client_id, conn in list(self.clients.items()):
            if client_id != exclude_id:
                try:
                    conn.send(data)
                except:
                    del self.clients[client_id]

    def handle_client(self, conn, client_id):
        # Envoyer l'ID au nouveau client
        conn.send((json.dumps({"type": "init", "id": client_id}) + "\n").encode())

        while True:
            try:
                data = conn.recv(2048).decode()
                if not data: break

                # Supporte plusieurs messages JSON collés (simple délimiteur par ligne)
                for line in data.strip().split("\n"):
                    if not line: continue
                    msg = json.loads(line)
                    msg["player_id"] = client_id
                    self.broadcast(msg, exclude_id=client_id)
            except:
                break
        
        print(f"Client {client_id} déconnecté.")
        del self.clients[client_id]
        self.broadcast({"type": "quit", "player_id": client_id})
        conn.close()

    def run(self):
        while True:
            conn, addr = self.server.accept()
            self.current_id += 1
            self.clients[self.current_id] = conn
            print(f"Nouveau client : {addr} avec ID {self.current_id}")
            thread = threading.Thread(target=self.handle_client, args=(conn, self.current_id))
            thread.daemon = True
            thread.start()

if __name__ == "__main__":
    s = Server()
    s.run()
