import socket
import threading
import json

class NetworkClient:
    def __init__(self, host="localhost", port=5555):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.player_id = None
        self.other_players_data = {} # id -> data
        self.host = host
        self.port = port
        self.running = False

    def connect(self):
        try:
            self.sock.connect((self.host, self.port))
            self.running = True
            thread = threading.Thread(target=self.listen)
            thread.daemon = True
            thread.start()
            return True
        except Exception as e:
            print(f"Erreur de connexion : {e}")
            return False

    def listen(self):
        buffer = ""
        while self.running:
            try:
                data = self.sock.recv(2048).decode()
                if not data: break
                
                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if not line: continue
                    msg = json.loads(line)
                    
                    if msg["type"] == "init":
                        self.player_id = msg["id"]
                    elif msg["type"] == "move":
                        pid = msg["player_id"]
                        self.other_players_data[pid] = msg
                    elif msg["type"] == "quit":
                        pid = msg["player_id"]
                        self.other_players_data[pid] = {"type": "quit"} # Mark as quit for Game
            except:
                break
        self.running = False

    def send(self, data):
        if self.running:
            try:
                msg = (json.dumps(data) + "\n").encode()
                self.sock.send(msg)
            except:
                self.running = False