# ClassChat — Code Explanation (Line-by-Line)

This document explains **every part of every file** in the ClassChat project.

---

## 📁 File 1: `server_basic.py` (Task 01 — Echo Server)

### Imports

```python
import socket
```

- Imports Python's built-in `socket` module for network communication.

### Configuration

```python
HOST = '127.0.0.1'   # Localhost — means the server runs on this machine
PORT = 12345          # The port number the server listens on
```

- `127.0.0.1` is the **loopback address** (localhost). It means the server only accepts local connections.
- `PORT` is an arbitrary number between 1024-65535. We use `12345`.

### `start_server()` function

```python
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
```

- `socket.AF_INET` → Use IPv4 addressing
- `socket.SOCK_STREAM` → Use TCP protocol (reliable, ordered delivery)

```python
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
```

- Allows the port to be reused immediately after the server stops. Without this, you'd get "Address already in use" errors.

```python
server_socket.bind((HOST, PORT))
```

- Binds (attaches) the socket to the IP address and port. The server is now "listening" at this address.

```python
server_socket.listen(5)
```

- Puts the socket in listening mode. `5` is the backlog — how many pending connections can queue up.

```python
client_socket, client_address = server_socket.accept()
```

- **Blocks** (waits) until a client connects. Returns:
  - `client_socket` — A new socket for communicating with this specific client
  - `client_address` — The client's IP and port (e.g., `('127.0.0.1', 54321)`)

### `handle_client()` function

```python
data = client_socket.recv(1024)
```

- Receives up to 1024 bytes from the client. **Blocks** until data arrives.
- Returns `b''` (empty bytes) if the client disconnects.

```python
message = data.decode('utf-8')
```

- Converts raw bytes to a human-readable string using UTF-8 encoding.

```python
response = f"[Echo] {message}"
client_socket.send(response.encode('utf-8'))
```

- Creates an echo response and sends it back. `encode('utf-8')` converts the string back to bytes for transmission.

```python
except ConnectionResetError:
```

- Catches the error when a client suddenly disconnects without closing properly (e.g., closing the terminal window).

---

## 📁 File 2: `client_basic.py` (Task 01 — Basic Client)

### `start_client()` function

```python
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
```

- Creates a TCP socket (same as server).

```python
client_socket.connect((HOST, PORT))
```

- Connects to the server at the specified host and port. This triggers the server's `accept()`.

```python
message = input("You: ")
```

- Reads keyboard input from the user.

```python
if message.lower() == 'quit':
    break
```

- If the user types "quit", exit the loop and disconnect.

```python
client_socket.send(message.encode('utf-8'))
```

- Sends the user's message to the server as bytes.

```python
response = client_socket.recv(1024)
print(f"Server: {response.decode('utf-8')}")
```

- Receives the server's echo response and prints it.

```python
except ConnectionRefusedError:
```

- This error occurs when trying to connect but no server is running.

---

## 📁 File 3: `server_multi.py` (Task 02 — Multi-Threaded Server)

### Imports

```python
import socket
import threading
```

- `threading` module allows us to run multiple functions concurrently (one per client).

### Global Variables

```python
clients = []              # List of (socket, address) tuples
clients_lock = threading.Lock()  # Thread-safe lock
```

- `clients` stores all active connections.
- `clients_lock` is a **mutex lock** — ensures only one thread modifies `clients` at a time, preventing race conditions.

### `broadcast()` function

```python
def broadcast(message, sender_socket=None):
    with clients_lock:
        for client_sock, addr in clients:
            if client_sock != sender_socket:
                client_sock.send(message.encode('utf-8'))
```

- Sends a message to **all connected clients** except the sender.
- `with clients_lock:` acquires the lock before reading the list (thread safety).

### `handle_client()` function

```python
with clients_lock:
    clients.append((client_socket, client_address))
```

- Safely adds the new client to the shared list.

```python
broadcast(f"[SERVER] {client_address}: {message}", client_socket)
```

- When a client sends a message, relay it to everyone else.

```python
clients[:] = [(s, a) for s, a in clients if s != client_socket]
```

- When a client disconnects, remove them from the list. `clients[:]` modifies the list **in place** (important for thread safety).

### `start_server()` — Threading Part

```python
client_thread = threading.Thread(
    target=handle_client,
    args=(client_socket, client_address),
    daemon=True
)
client_thread.start()
```

- Creates a **new thread** for each client connection.
- `target` = the function to run in the thread.
- `args` = arguments passed to that function.
- `daemon=True` = thread dies when the main program exits.
- `.start()` begins execution immediately.

---

## 📁 File 4: `client_select.py` (Task 02 — I/O Multiplexing Client)

### Imports

```python
import select
import sys
```

- `select` provides the I/O multiplexing function `select.select()`.
- `sys` gives access to `sys.stdin` (keyboard input stream).

### The Core: `select.select()`

```python
readable, _, _ = select.select(
    [client_socket, sys.stdin],  # Read list
    [],                           # Write list
    [],                           # Exception list
    1.0                           # Timeout
)
```

This is the **heart of I/O multiplexing**:
- **Argument 1**: List of sources to monitor for incoming data
  - `client_socket` — messages from the server
  - `sys.stdin` — keyboard input from the user
- **Argument 2**: Write list (unused here)
- **Argument 3**: Exception list (unused here)
- **Argument 4**: Timeout — wait 1 second, then check again
- **Returns**: `readable` = list of sources that have data ready

### Processing Readable Sources

```python
for source in readable:
    if source is client_socket:
        # Data from server — display it
        data = client_socket.recv(1024)
        print(f"\n{data.decode('utf-8')}")
    elif source is sys.stdin:
        # User typed something — send it
        message = sys.stdin.readline().strip()
        client_socket.send(message.encode('utf-8'))
```

- If the **socket** is readable → server sent a message → display it
- If **stdin** is readable → user typed something → send it to server
- This allows **simultaneous** sending and receiving without blocking!

---

## 📁 File 5: `server.py` (Task 03 — Full ClassChat Server)

### Imports

```python
import socket
import threading
import json
```

- `json` module for encoding/decoding JSON messages.

### Client Management

```python
connected_clients = {}        # { "Alice": socket_object, "Bob": socket_object }
clients_lock = threading.Lock()
```

- Uses a **dictionary** (not a list) to map usernames to their sockets. This allows looking up clients by name.

### `register_client()` function

```python
client_socket.send("Enter your username: ".encode('utf-8'))
username = client_socket.recv(1024).decode('utf-8').strip()
```

- Asks the client for a username, receives it.

```python
if username in connected_clients:
    client_socket.send(f"Username '{username}' is already taken.\n".encode('utf-8'))
    return None
```

- Prevents duplicate usernames.

```python
connected_clients[username] = client_socket
```

- Registers the user by storing their socket object with their name as the key.

### `forward_message()` function

```python
def forward_message(sender, receiver, text):
    with clients_lock:
        if receiver in connected_clients:
            receiver_socket = connected_clients[receiver]
        else:
            return False  # Receiver not online!
```

- Looks up the receiver in the dictionary.
- Returns `False` if the user isn't connected (error handling requirement).

```python
message = json.dumps({
    "status": "1",
    "sender": sender,
    "receiver": receiver,
    "text": text
})
```

- `json.dumps()` converts a Python dictionary to a JSON string. This is the format required by the assignment.

```python
display_msg = f"<{sender}>: {text}"
receiver_socket.send(display_msg.encode('utf-8'))
```

- Sends a formatted display message to the receiver's socket.

### `handle_client()` — Message Parsing

```python
if ':' not in raw_message:
    client_socket.send("[ClassChat] Invalid format! Use: receiver:message\n".encode('utf-8'))
    continue
```

- Validates the message format. Must contain `:` separator.

```python
receiver, text = raw_message.split(':', 1)
```

- `split(':', 1)` splits on the **first** colon only. This allows colons in the message text.
  - `"Bob:Hi, how are you?"` → `receiver="Bob"`, `text="Hi, how are you?"`

```python
success = forward_message(username, receiver, text)
if not success:
    client_socket.send(
        f"[ClassChat] User '{receiver}' is not online.\n".encode('utf-8')
    )
```

- Tries to deliver the message. If the receiver is not found, informs the sender.

### Cleanup on Disconnect

```python
finally:
    with clients_lock:
        if username in connected_clients:
            del connected_clients[username]
    notify_all(f"[ClassChat] {username} has left the chat.", username)
    client_socket.close()
```

- When a client disconnects (normally or by error):
  1. Remove them from the `connected_clients` dictionary
  2. Notify all other users
  3. Close the socket

---

## 📁 File 6: `client.py` (Task 03 — Full ClassChat Client)

### `receive_messages()` function (Receiver Thread)

```python
def receive_messages(client_socket, stop_event):
    while not stop_event.is_set():
        data = client_socket.recv(4096)
        print(f"\n{data.decode('utf-8')}")
```

- Runs in a **separate thread** continuously listening for incoming messages.
- `stop_event` is a `threading.Event()` — a flag to signal this thread to stop.
- `stop_event.is_set()` returns `True` when the main thread calls `stop_event.set()`.

### `start_client()` — Registration

```python
prompt = client_socket.recv(1024).decode('utf-8')
username = input("input your user name:")
client_socket.send(username.encode('utf-8'))
```

- Receives the "Enter username" prompt from the server.
- Takes user's name input and sends it.

### Starting the Receiver Thread

```python
stop_event = threading.Event()
recv_thread = threading.Thread(
    target=receive_messages,
    args=(client_socket, stop_event),
    daemon=True
)
recv_thread.start()
```

- Creates an `Event` object for coordinating shutdown.
- Starts the receiver function in a background thread.
- While this thread listens for incoming messages, the **main thread** handles user input.

### Main Input Loop

```python
while not stop_event.is_set():
    message = input("")
    if message.lower() == 'quit':
        client_socket.send('quit'.encode('utf-8'))
        break
    client_socket.send(message.encode('utf-8'))
```

- Continuously reads user input.
- Sends everything to the server in `receiver:message` format.
- If user types "quit", tells the server and exits.

### Clean Shutdown

```python
stop_event.set()  # Tell receiver thread to stop
client_socket.close()
```

- Setting the event causes the receiver thread's `while not stop_event.is_set()` to become `False`, ending the loop.

---

## Key Python Concepts Reference

### `socket.AF_INET` vs `socket.AF_INET6`
- `AF_INET` = IPv4 (e.g., `192.168.1.1`)
- `AF_INET6` = IPv6 (e.g., `::1`)

### `socket.SOCK_STREAM` vs `socket.SOCK_DGRAM`
- `SOCK_STREAM` = **TCP** (reliable, ordered, connection-based)
- `SOCK_DGRAM` = **UDP** (unreliable, fast, connectionless)

### `encode()` and `decode()`
- Sockets transmit **bytes**, not strings
- `"hello".encode('utf-8')` → `b'hello'` (string to bytes)
- `b'hello'.decode('utf-8')` → `"hello"` (bytes to string)

### `threading.Lock()`
- Prevents race conditions when multiple threads access shared data
- `with lock:` automatically acquires and releases the lock

### `threading.Event()`
- A thread-safe boolean flag
- `.set()` → makes it `True`
- `.is_set()` → checks if `True`
- Used to coordinate shutdown between threads

### `json.dumps()` and `json.loads()`
- `json.dumps(dict)` → converts Python dictionary to JSON string
- `json.loads(string)` → converts JSON string to Python dictionary

---

## Complete Flow Example (Task 03)

```
1. Start server.py              → Server listening on port 12347
2. Start client.py (Alice)      → Connects, sends username "Alice"
3. Server registers Alice        → connected_clients = {"Alice": <socket>}
4. Start client.py (Bob)        → Connects, sends username "Bob"
5. Server registers Bob          → connected_clients = {"Alice": ..., "Bob": ...}
6. Alice types "Bob:Hello!"     → Client sends "Bob:Hello!" to server
7. Server parses message         → receiver="Bob", text="Hello!"
8. Server creates JSON           → {"status":"1","sender":"Alice","receiver":"Bob","text":"Hello!"}
9. Server forwards to Bob        → Bob's socket receives "<Alice>: Hello!"
10. Bob types "Alice:Hi back!"  → Server forwards to Alice
11. Alice sees "<Bob>: Hi back!"
12. Bob types "quit"             → Server removes Bob, notifies Alice
```
