"""
ClassChat - Task 02: Multi-Client TCP Server (Threading)
=========================================================
A TCP server that uses threading to handle multiple clients
concurrently. Each client connection is handled in its own thread.

Usage: python server_multi.py
"""

import socket
import threading

# ──────────────────────────────────────────────
# Server Configuration
# ──────────────────────────────────────────────
HOST = '127.0.0.1'
PORT = 12346

# Thread-safe list of connected clients
clients = []
clients_lock = threading.Lock()

def broadcast(message, sender_socket=None):
    """Send a message to all connected clients except the sender."""
    with clients_lock:
        for client_sock, addr in clients:
            if client_sock != sender_socket:
                try:
                    client_sock.send(message.encode('utf-8'))
                except Exception:
                    pass

def handle_client(client_socket, client_address):
    """Handle communication with a single client in a separate thread."""
    print(f"[SERVER] New connection from {client_address}")
    
    # Add client to the list
    with clients_lock:
        clients.append((client_socket, client_address))
    
    # Notify everyone about the new connection
    broadcast(f"[SERVER] {client_address} has joined the chat!", client_socket)
    
    try:
        while True:
            # Receive message from the client
            data = client_socket.recv(1024)
            
            if not data:
                break
            
            message = data.decode('utf-8')
            print(f"[SERVER] {client_address}: {message}")
            
            # Broadcast message to all other clients
            broadcast(f"{client_address}: {message}", client_socket)
            
            # Send acknowledgment back to sender
            client_socket.send(f"[Echo] {message}".encode('utf-8'))
            
    except ConnectionResetError:
        print(f"[SERVER] {client_address} disconnected unexpectedly.")
    except Exception as e:
        print(f"[SERVER] Error with {client_address}: {e}")
    finally:
        # Remove client from the list
        with clients_lock:
            clients[:] = [(s, a) for s, a in clients if s != client_socket]
        
        broadcast(f"[SERVER] {client_address} has left the chat.", client_socket)
        client_socket.close()
        print(f"[SERVER] {client_address} connection closed.")

def start_server():
    """Create and start the multi-client TCP server using threads."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    
    print(f"[SERVER] Multi-client server started on {HOST}:{PORT}")
    print("[SERVER] Waiting for connections...")
    
    try:
        while True:
            # Accept new client connections
            client_socket, client_address = server_socket.accept()
            
            # Create a new thread for each client
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address),
                daemon=True
            )
            client_thread.start()
            
            with clients_lock:
                active = len(clients)
            print(f"[SERVER] Active connections: {active + 1}")
            
    except KeyboardInterrupt:
        print("\n[SERVER] Server shutting down...")
    finally:
        # Close all client connections
        with clients_lock:
            for client_sock, _ in clients:
                client_sock.close()
        server_socket.close()
        print("[SERVER] Server closed.")

if __name__ == "__main__":
    start_server()
