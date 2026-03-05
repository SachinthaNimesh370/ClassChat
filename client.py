"""
ClassChat - Task 03: Full ClassChat Client
============================================
A TCP client for ClassChat that supports:
  - Username-based registration
  - Sending messages to specific users (receiver:message format)
  - Simultaneous send/receive using threading
  - Viewing online users
  - JSON-based message protocol

Usage: python client.py
"""

import socket
import threading
import sys
import argparse

# ──────────────────────────────────────────────
# Client Configuration
# ──────────────────────────────────────────────
HOST = '127.0.0.1'
PORT = 12347


def receive_messages(client_socket, stop_event):
    """
    Continuously receive and display messages from the server.
    Runs in a separate thread so the user can type simultaneously.
    """
    while not stop_event.is_set():
        try:
            data = client_socket.recv(4096)
            if not data:
                print("\n[ClassChat] Server disconnected.")
                stop_event.set()
                break
            
            message = data.decode('utf-8')
            # Print the received message
            print(f"\n{message}")
            
            # Re-display the input prompt
            if not stop_event.is_set():
                sys.stdout.write("")
                sys.stdout.flush()
                
        except ConnectionResetError:
            print("\n[ClassChat] Connection lost.")
            stop_event.set()
            break
        except OSError:
            # Socket was closed
            break
        except Exception as e:
            if not stop_event.is_set():
                print(f"\n[ClassChat] Receive error: {e}")
            break


def start_client():
    """Start the ClassChat client."""
    
    # Create TCP socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        # Connect to ClassChat server
        client_socket.connect((HOST, PORT))
        print("=" * 50)
        print("       ClassChat Client - Task 03")
        print("=" * 50)
        
        # Receive the username prompt from server
        prompt = client_socket.recv(1024).decode('utf-8')
        print(prompt, end='')
        
        # Send username
        username = input("input your user name:")
        client_socket.send(username.encode('utf-8'))
        
        # Receive welcome message
        welcome = client_socket.recv(4096).decode('utf-8')
        print(welcome)
        
        if "Disconnecting" in welcome:
            client_socket.close()
            return
        
        # Create a stop event for clean shutdown
        stop_event = threading.Event()
        
        # Start the receiver thread
        recv_thread = threading.Thread(
            target=receive_messages,
            args=(client_socket, stop_event),
            daemon=True
        )
        recv_thread.start()
        
        # Main loop: read user input and send messages
        print("─" * 50)
        print("Format: receiver_name:your message")
        print("Commands: 'online' = see online users | 'quit' = exit")
        print("─" * 50)
        
        while not stop_event.is_set():
            try:
                message = input("")
                
                if stop_event.is_set():
                    break
                
                if not message:
                    continue
                
                if message.lower() == 'quit':
                    client_socket.send('quit'.encode('utf-8'))
                    break
                
                # Send the message to server
                client_socket.send(message.encode('utf-8'))
                
            except EOFError:
                break
            except KeyboardInterrupt:
                print("\n[ClassChat] Interrupted.")
                break
        
        # Signal the receiver thread to stop
        stop_event.set()
        
    except ConnectionRefusedError:
        print(f"[ClassChat] Could not connect to server at {HOST}:{PORT}")
        print("[ClassChat] Make sure the server is running.")
    except Exception as e:
        print(f"[ClassChat] Error: {e}")
    finally:
        client_socket.close()
        print("[ClassChat] Disconnected from ClassChat.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='ClassChat Client')
    parser.add_argument('--host', default='127.0.0.1',
                        help='Server host/IP to connect to (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=12347,
                        help='Server port to connect to (default: 12347)')
    args = parser.parse_args()

    # Override module-level HOST and PORT
    HOST = args.host
    PORT = args.port

    start_client()
