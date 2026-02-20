# ClassChat Assignment — Full Explanation

## Overview

This assignment is about building **ClassChat**, an online chat system for students to communicate with their instructor and classmates using **Socket Programming in Python**. It is a simplified version of messaging apps like WhatsApp or WeChat.

The project is divided into **3 tasks**, each building on the previous one:

| Task | Marks | Description |
|------|-------|-------------|
| Task 01 | 25 | Basic server-client TCP communication |
| Task 02 | 35 | I/O multiplexing + multi-client server |
| Task 03 | 40 | Full client-to-client chat via server |

---

## What is Socket Programming?

A **socket** is an endpoint for communication between two machines over a network. Think of it like a phone — both sides need one to talk.

Python's `socket` module gives us all the tools:

| Function | Purpose |
|----------|---------|
| `socket()` | Create a new socket |
| `bind()` | Attach the socket to an IP address and port |
| `listen()` | Start listening for connections |
| `accept()` | Accept an incoming connection |
| `connect()` | Connect to a server |
| `send()` | Send data |
| `recv()` | Receive data |
| `close()` | Close the socket |

---

## Task 01: Basic Server-Client Communication [25 marks]

### Goal
Build a simple **echo server** and **client** that communicate over TCP.

### How It Works

```
Client                    Server
  |                         |
  |--- connect() --------→ | accept()
  |                         |
  |--- send("Hello") ----→ | recv()
  |                         |
  |←-- "[Echo] Hello" ---- | send()
  |                         |
  |--- close() ---------→  | close()
```

### Server Steps
1. **Create socket** — `socket.socket(AF_INET, SOCK_STREAM)` creates a TCP socket
2. **Bind** — `bind((HOST, PORT))` assigns an address to the socket
3. **Listen** — `listen(5)` starts waiting for connections (backlog of 5)
4. **Accept** — `accept()` blocks until a client connects, returns a new socket
5. **Receive** — `recv(1024)` reads up to 1024 bytes of data
6. **Send** — `send()` echoes the message back
7. **Close** — `close()` terminates the connection

### Client Steps
1. **Create socket** — Same as server
2. **Connect** — `connect((HOST, PORT))` connects to the server
3. **Send** — Sends user input to the server
4. **Receive** — Gets the echoed response
5. **Close** — Disconnects when user types 'quit'

### Files
- **`server_basic.py`** — The echo server
- **`client_basic.py`** — The client

### How to Run
```bash
# Terminal 1 — Start the server
python server_basic.py

# Terminal 2 — Start a client
python client_basic.py
```

---

## Task 02: I/O Multiplexing + Multi-Client Server [35 marks]

### Goal
Two improvements over Task 01:
1. **Client-side**: Use `select()` for I/O multiplexing so the client can send AND receive simultaneously
2. **Server-side**: Use **threading** so the server can handle multiple clients at the same time

### What is I/O Multiplexing?

Normally, `recv()` blocks the program — it waits until data arrives. This means the client can't read keyboard input while waiting for server messages.

**I/O Multiplexing** (using `select()`) solves this by monitoring multiple input sources at once:
- The **socket** (incoming server messages)
- **stdin** (keyboard input from user)

```python
readable, _, _ = select.select([client_socket, sys.stdin], [], [], 1.0)
```

This line says: *"Wait up to 1 second and tell me which sources have data ready."*

### What is Threading?

The Task 01 server handles only **one** client at a time. To support multiple clients, we use **threads** — each client gets its own thread that runs independently.

```python
client_thread = threading.Thread(target=handle_client, args=(socket, address))
client_thread.start()
```

### Server Methods for Multi-Client
The assignment lists 3 options:
1. `socketserver` module
2. **Thread + socket** ← We use this
3. I/O multiplexing

### Files
- **`server_multi.py`** — Multi-threaded server
- **`client_select.py`** — Client with `select()` I/O multiplexing

### How to Run
```bash
# Terminal 1 — Start the server
python server_multi.py

# Terminal 2 — Client 1
python client_select.py

# Terminal 3 — Client 2
python client_select.py
```

---

## Task 03: Full ClassChat System [40 marks]

### Goal
Build the complete ClassChat where clients communicate **with each other** through the server.

### Core Functions
1. **Client Management** — Register clients by username, track who's online, handle disconnections
2. **Receive Message** — Server receives messages from any sending client
3. **Forward Message** — Server routes the message to the intended receiver

### JSON Message Format
Messages between client and server use JSON:

```json
{
    "status": "1",
    "sender": "Alice",
    "receiver": "Bob",
    "text": "Hi, do you know how TCP works?"
}
```

### How Client-to-Client Chat Works

```
Alice (Client)          Server              Bob (Client)
    |                     |                     |
    |--- "Alice" -------→ | (register)          |
    |                     |←--- "Bob" --------- | (register)
    |                     |                     |
    |--- "Bob:Hi!" -----→ | (parse message)     |
    |                     |--- "<Alice>: Hi!" → | (forward)
    |                     |                     |
    |←-- confirmation --- |                     |
```

### Error Handling
If Alice tries to message someone who is NOT online:
```
Alice> Charlie:Hello!
[ClassChat] User 'Charlie' is not online. Message not delivered.
```

### Client Message Format
Users type messages as: `receiver:message`
```
Bob:Hi, do you know how TCP works?
```

### Special Commands
- `online` — See who is currently connected
- `quit` — Disconnect from ClassChat

### Files
- **`server.py`** — The full ClassChat server
- **`client.py`** — The full ClassChat client

### How to Run (Demo like Figure 3 in assignment)
```bash
# Terminal 1 — Start the ClassChat server
python server.py

# Terminal 2 — Alice connects
python client.py
# Type: Alice (as username)

# Terminal 3 — Bob connects
python client.py
# Type: Bob (as username)

# In Alice's terminal, type:
Bob:Hi, do you know how TCP works?

# In Bob's terminal, you'll see:
# <Alice>: Hi, do you know how TCP works?

# Bob replies:
Alice:Sure, it is not hard to understand.

# Alice sees:
# <Bob>: Sure, it is not hard to understand.
```

---

## Summary of All Files

| File | Task | Description |
|------|------|-------------|
| `server_basic.py` | 01 | Simple echo server (one client) |
| `client_basic.py` | 01 | Simple client |
| `server_multi.py` | 02 | Multi-threaded server |
| `client_select.py` | 02 | Client with `select()` multiplexing |
| `server.py` | 03 | Full ClassChat server |
| `client.py` | 03 | Full ClassChat client |

---

## Key Concepts Used

| Concept | Where Used | Why |
|---------|-----------|-----|
| TCP Sockets | All tasks | Reliable, ordered communication |
| `select()` | Task 02 client | Monitor multiple I/O sources simultaneously |
| Threading | Task 02 & 03 servers | Handle multiple clients concurrently |
| JSON | Task 03 | Standard message format for network transmission |
| Exception Handling | All tasks | Gracefully handle disconnections and errors |
