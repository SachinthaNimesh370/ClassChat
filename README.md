# ClassChat — Socket Programming Assignment

A client-server chat system built with Python socket programming, progressing through 3 tasks.

## Prerequisites

- **Python 3.x** installed on your system

---

## Task 01 — Basic Server-Client (Echo)

A simple echo server that handles one client at a time.

```bash
# Terminal 1: Start the server
py server_basic.py

# Terminal 2: Start a client
py client_basic.py
```

- Type a message and press Enter → server echoes it back
- Type `quit` to disconnect

---

## Task 02 — Multi-Client Server + I/O Multiplexing

Server uses **threading** for multiple clients. Client uses **`select()`** for simultaneous send/receive.

```bash
# Terminal 1: Start the server
py server_multi.py

# Terminal 2: Client 1
py client_select.py

# Terminal 3: Client 2
py client_select.py
```

- Messages are broadcast to all other connected clients
- Type `quit` to disconnect

---

## Task 03 — Full ClassChat (Client-to-Client)

Complete chat system with usernames, JSON message routing, and error handling.

```bash
# Terminal 1: Start the ClassChat server
py server.py

# Terminal 2: Alice
py client.py
# When prompted, type: Alice

# Terminal 3: Bob
py client.py
# When prompted, type: Bob
```

### Sending Messages

Format: `receiver_name:your message`

```
Bob:Hi, do you know how TCP works?
```

Bob will see:
```
<Alice>: Hi, do you know how TCP works?
```

### Commands

| Command | Description |
|---------|-------------|
| `online` | See all connected users |
| `quit` | Disconnect from ClassChat |

---

## Port Reference

| Task | Server File | Port |
|------|-------------|------|
| 01 | `server_basic.py` | 12345 |
| 02 | `server_multi.py` | 12346 |
| 03 | `server.py` | 12347 |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `python` not found | Use `py` instead of `python` on Windows |
| Address already in use | Wait a few seconds or change the PORT in the server file |
| Connection refused | Make sure the server is running before starting clients |
| `Ctrl+C` to stop | Press `Ctrl+C` in the server terminal to shut it down |
