"""
ClassChat - Task 01: Basic TCP Server
======================================
A simple TCP server that handles one client at a time.
The server receives messages from a client and echoes them back.

Usage: python server_basic.py
"""

import socket

# ──────────────────────────────────────────────
# Server Configuration
# ──────────────────────────────────────────────
HOST = '127.0.0.1'   # Localhost address
PORT = 12345          # Port number for the server

def start_server():
    """Create and start the basic TCP echo server."""
    
    # Step 1: Create a TCP socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Allow address reuse (avoids "Address already in use" error)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    # Step 2: Bind the socket to the host and port
    server_socket.bind((HOST, PORT))
    
    # Step 3: Listen for incoming client connections (backlog = 5)
    server_socket.listen(5)
    print(f"[SERVER] Server started on {HOST}:{PORT}")
    print("[SERVER] Waiting for client connections...")
    
    try:
        while True:
            # Step 4: Accept a client connection
            client_socket, client_address = server_socket.accept()
            print(f"[SERVER] Client connected from {client_address}")
            
            # Handle the connected client
            handle_client(client_socket, client_address)
            
    except KeyboardInterrupt:
        print("\n[SERVER] Server shutting down...")
    finally:
        server_socket.close()
        print("[SERVER] Server closed.")

def handle_client(client_socket, client_address):
    """
    Handle communication with a single client.
    Receives messages and echoes them back.
    """
    try:
        while True:
            # Step 5: Receive message from client
            data = client_socket.recv(1024)
            
            if not data:
                # Client disconnected
                print(f"[SERVER] Client {client_address} disconnected.")
                break
            
            message = data.decode('utf-8')
            print(f"[SERVER] Received from {client_address}: {message}")
            
            # Step 6: Send acknowledgment/echo back to client
            response = f"[Echo] {message}"
            client_socket.send(response.encode('utf-8'))
            print(f"[SERVER] Sent back to {client_address}: {response}")
            
    except ConnectionResetError:
        print(f"[SERVER] Connection with {client_address} was reset.")
    except Exception as e:
        print(f"[SERVER] Error with {client_address}: {e}")
    finally:
        # Step 7: Close the client connection
        client_socket.close()
        print(f"[SERVER] Connection with {client_address} closed.")

if __name__ == "__main__":
    start_server()
