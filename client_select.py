"""
ClassChat - Task 02: Client with I/O Multiplexing (select)
===========================================================
A TCP client that uses select() for I/O multiplexing, allowing
simultaneous sending and receiving of messages without blocking.
The client is activated when either:
  - Data arrives from the server (socket is readable)
  - User types on the keyboard (stdin is readable)

Usage: python client_select.py
"""

import socket
import select
import sys

# ──────────────────────────────────────────────
# Client Configuration
# ──────────────────────────────────────────────
HOST = '127.0.0.1'
PORT = 12346

def start_client():
    """Start the client with I/O multiplexing using select()."""
    
    # Create TCP socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        client_socket.connect((HOST, PORT))
        print(f"[CLIENT] Connected to server at {HOST}:{PORT}")
        print("[CLIENT] Type your message (type 'quit' to exit):\n")
        
        while True:
            # Use select() to monitor both stdin and the socket
            # This is the I/O multiplexing - check which input sources are ready
            readable, _, _ = select.select(
                [client_socket, sys.stdin],  # Read list
                [],                           # Write list (not used)
                [],                           # Exception list (not used)
                1.0                           # Timeout in seconds
            )
            
            for source in readable:
                if source is client_socket:
                    # ── Data arrived from server ──
                    try:
                        data = client_socket.recv(1024)
                        if not data:
                            print("\n[CLIENT] Server disconnected.")
                            return
                        message = data.decode('utf-8')
                        print(f"\n{message}")
                        sys.stdout.write("You: ")
                        sys.stdout.flush()
                    except ConnectionResetError:
                        print("\n[CLIENT] Connection lost.")
                        return
                        
                elif source is sys.stdin:
                    # ── User typed on keyboard ──
                    message = sys.stdin.readline().strip()
                    
                    if message.lower() == 'quit':
                        print("[CLIENT] Disconnecting...")
                        return
                    
                    if message:
                        try:
                            client_socket.send(message.encode('utf-8'))
                        except BrokenPipeError:
                            print("[CLIENT] Connection to server broken.")
                            return
                    
                    sys.stdout.write("You: ")
                    sys.stdout.flush()
                    
    except ConnectionRefusedError:
        print(f"[CLIENT] Could not connect to {HOST}:{PORT}")
        print("[CLIENT] Make sure the server is running.")
    except KeyboardInterrupt:
        print("\n[CLIENT] Interrupted by user.")
    except Exception as e:
        print(f"[CLIENT] Error: {e}")
    finally:
        client_socket.close()
        print("[CLIENT] Connection closed.")

if __name__ == "__main__":
    start_client()
