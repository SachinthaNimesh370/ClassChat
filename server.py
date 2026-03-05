"""
ClassChat - Task 03: Full ClassChat Server
============================================
A multi-client chat server that supports client-to-client communication.
The server manages connected clients by username, receives messages in
JSON format, and forwards them to the specified receiver.

Core functions:
  1. Client management (register, track, remove clients by username)
  2. Receive message from a sending client
  3. Forward message to a receiving client

JSON Message Format:
  {
      "status": "1",
      "sender": "Alice",
      "receiver": "Bob",
      "text": "Hi, do you know how TCP works?"
  }

Usage: python server.py
"""

import socket
import threading
import json
import argparse

# ──────────────────────────────────────────────
# Server Configuration
# ──────────────────────────────────────────────
HOST = '127.0.0.1'
PORT = 12347

# Dictionary to store connected clients: { username: client_socket }
connected_clients = {}
clients_lock = threading.Lock()


def register_client(client_socket):
    """
    Register a new client by receiving their username.
    Returns the username string if successful, None otherwise.
    """
    try:
        # Ask the client to send their username
        client_socket.send("Enter your username: ".encode('utf-8'))
        username = client_socket.recv(1024).decode('utf-8').strip()
        
        if not username:
            client_socket.send("Invalid username. Disconnecting.\n".encode('utf-8'))
            return None
        
        with clients_lock:
            if username in connected_clients:
                client_socket.send(
                    f"Username '{username}' is already taken. Disconnecting.\n".encode('utf-8')
                )
                return None
            
            # Register the client
            connected_clients[username] = client_socket
        
        print(f"Add new client: {username}")
        print(f"{connected_clients}")
        
        # Confirm registration to the client
        client_socket.send(
            f"Welcome to ClassChat, {username}! You are now connected.\n"
            f"Send messages in format: receiver:message\n"
            f"Type 'online' to see who is online. Type 'quit' to exit.\n".encode('utf-8')
        )
        
        # Notify all other clients
        notify_all(f"[ClassChat] {username} has joined the chat!", username)
        
        return username
        
    except Exception as e:
        print(f"[SERVER] Registration error: {e}")
        return None


def notify_all(message, exclude_user=None):
    """Send a notification to all connected clients except the excluded user."""
    with clients_lock:
        for user, sock in connected_clients.items():
            if user != exclude_user:
                try:
                    sock.send(message.encode('utf-8'))
                except Exception:
                    pass


def forward_message(sender, receiver, text):
    """
    Forward a message from sender to receiver.
    Returns True if delivered, False if receiver not found.
    """
    with clients_lock:
        if receiver in connected_clients:
            receiver_socket = connected_clients[receiver]
        else:
            return False
    
    # Build JSON message
    message = json.dumps({
        "status": "1",
        "sender": sender,
        "receiver": receiver,
        "text": text
    })
    
    try:
        # Format the display message for the receiver
        display_msg = f"<{sender}>: {text}"
        receiver_socket.send(display_msg.encode('utf-8'))
        print(f"Send from: {sender} to: {receiver}")
        return True
    except Exception as e:
        print(f"[SERVER] Failed to deliver message to {receiver}: {e}")
        return False


def handle_client(client_socket, client_address):
    """Handle a connected client: register and process messages."""
    
    # Step 1: Register the client with a username
    username = register_client(client_socket)
    
    if username is None:
        client_socket.close()
        return
    
    # Step 2: Listen for messages from this client
    try:
        while True:
            data = client_socket.recv(4096)
            
            if not data:
                break
            
            raw_message = data.decode('utf-8').strip()
            
            # Handle special commands
            if raw_message.lower() == 'quit':
                break
            
            if raw_message.lower() == 'online':
                with clients_lock:
                    online_users = list(connected_clients.keys())
                online_list = ", ".join(online_users)
                client_socket.send(
                    f"[ClassChat] Online users: {online_list}\n".encode('utf-8')
                )
                continue
            
            # Parse the message format: receiver:message_text
            if ':' not in raw_message:
                client_socket.send(
                    "[ClassChat] Invalid format! Use: receiver:message\n".encode('utf-8')
                )
                continue
            
            # Split only on the first colon
            receiver, text = raw_message.split(':', 1)
            receiver = receiver.strip()
            text = text.strip()
            
            if not receiver or not text:
                client_socket.send(
                    "[ClassChat] Both receiver and message are required.\n".encode('utf-8')
                )
                continue
            
            # Check if trying to message self
            if receiver == username:
                client_socket.send(
                    "[ClassChat] You cannot send a message to yourself!\n".encode('utf-8')
                )
                continue
            
            # Try to forward the message
            # Build JSON for logging
            json_msg = json.dumps({
                "status": "1",
                "sender": username,
                "receiver": receiver,
                "text": text
            }, indent=2)
            print(f"[SERVER] Message JSON:\n{json_msg}")
            
            success = forward_message(username, receiver, text)
            
            if success:
                # Confirm delivery to sender
                client_socket.send(
                    f"<{username}>:{receiver}:{text}\n".encode('utf-8')
                )
            else:
                # Receiver not found - handle the exception
                client_socket.send(
                    f"[ClassChat] User '{receiver}' is not online. "
                    f"Message not delivered.\n".encode('utf-8')
                )
                print(f"[SERVER] {username} tried to message {receiver}, "
                      f"but {receiver} is not in the system.")
    
    except ConnectionResetError:
        print(f"[SERVER] {username} disconnected unexpectedly.")
    except Exception as e:
        print(f"[SERVER] Error with {username}: {e}")
    finally:
        # Cleanup: Remove client from connected list
        with clients_lock:
            if username in connected_clients:
                del connected_clients[username]
        
        notify_all(f"[ClassChat] {username} has left the chat.", username)
        client_socket.close()
        print(f"[SERVER] {username} removed. Active users: "
              f"{list(connected_clients.keys())}")


def start_server():
    """Create and start the ClassChat server."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    
    print("=" * 50)
    print("       ClassChat Server - Task 03")
    print("=" * 50)
    print(f"[SERVER] Listening on {HOST}:{PORT}")
    print("[SERVER] Waiting for clients to connect...\n")
    
    try:
        while True:
            client_socket, client_address = server_socket.accept()
            
            # Handle each client in a new thread
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address),
                daemon=True
            )
            client_thread.start()
    
    except KeyboardInterrupt:
        print("\n[SERVER] Shutting down ClassChat server...")
    finally:
        # Close all client connections
        with clients_lock:
            for user, sock in connected_clients.items():
                try:
                    sock.send("[ClassChat] Server is shutting down.\n".encode('utf-8'))
                    sock.close()
                except Exception:
                    pass
        server_socket.close()
        print("[SERVER] Server closed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='ClassChat Server')
    parser.add_argument('--host', default='0.0.0.0',
                        help='Host/IP to bind the server (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=12347,
                        help='Port to bind the server (default: 12347)')
    args = parser.parse_args()

    # Override module-level HOST and PORT
    HOST = args.host
    PORT = args.port

    start_server()
