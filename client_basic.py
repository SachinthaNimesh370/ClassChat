"""
ClassChat - Task 01: Basic TCP Client
======================================
A simple TCP client that connects to the server,
sends messages, and receives echoed responses.

Usage: python client_basic.py
"""

import socket

# ──────────────────────────────────────────────
# Client Configuration
# ──────────────────────────────────────────────
HOST = '127.0.0.1'   # Server address
PORT = 12345          # Server port number

def start_client():
    """Create and start the basic TCP client."""
    
    # Step 1: Create a TCP socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        # Step 2: Connect to the server
        client_socket.connect((HOST, PORT))
        print(f"[CLIENT] Connected to server at {HOST}:{PORT}")
        print("[CLIENT] Type your message (type 'quit' to exit):\n")
        
        while True:
            # Step 3: Get user input
            message = input("You: ")
            
            if message.lower() == 'quit':
                print("[CLIENT] Disconnecting...")
                break
            
            if not message:
                continue
            
            try:
                # Step 4: Send message to server
                client_socket.send(message.encode('utf-8'))
                
                # Step 5: Receive response from server
                response = client_socket.recv(1024)
                
                if not response:
                    print("[CLIENT] Server disconnected.")
                    break
                
                print(f"Server: {response.decode('utf-8')}")
                
            except ConnectionResetError:
                print("[CLIENT] Connection to server was lost.")
                break
            except Exception as e:
                print(f"[CLIENT] Error: {e}")
                break
                
    except ConnectionRefusedError:
        print(f"[CLIENT] Could not connect to server at {HOST}:{PORT}")
        print("[CLIENT] Make sure the server is running.")
    except Exception as e:
        print(f"[CLIENT] Error: {e}")
    finally:
        # Step 6: Close the connection
        client_socket.close()
        print("[CLIENT] Connection closed.")

if __name__ == "__main__":
    start_client()
