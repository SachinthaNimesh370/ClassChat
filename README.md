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

## Deploying Across 2 PCs (LAN)

You can run the **server on one PC** and connect **clients from another PC** on the same network.

```
┌─────────────────────────────────────────────────┐
│                 SAME NETWORK                    │
│                                                 │
│  ┌──────────────┐        ┌──────────────┐       │
│  │    PC 1       │        │    PC 2       │      │
│  │  (Server)    │  TCP   │  (Client)    │       │
│  │              │◄──────►│              │       │
│  │ server.py ✅ │ :12347 │ client.py ✅ │       │
│  │ client.py ✅ │        │              │       │
│  └──────────────┘        └──────────────┘       │
└─────────────────────────────────────────────────┘
```

### Step 1: Connect both PCs to the same Wi-Fi / LAN

Both PCs **must** be on the **same network** (same Wi-Fi or same router).

### Step 2: Find PC 1's IP address

On **PC 1** (the server machine), open a terminal:

**macOS / Linux:**
```bash
ifconfig | grep "inet "
```

**Windows:**
```bash
ipconfig
```

Look for the **IPv4 Address** — something like `192.168.1.105`.
(Ignore `127.0.0.1` — that's localhost.)

### Step 3: Copy `client.py` to PC 2

Transfer `client.py` to PC 2 via USB, email, Google Drive, AirDrop, or Git.
PC 2 only needs `client.py`.

### Step 4: Start the server on PC 1

```bash
py server.py
```

You should see:
```
[SERVER] Listening on 0.0.0.0:12347
```

> `0.0.0.0` means the server accepts connections from any device on the network.

### Step 5: Start a client on PC 1 (optional)

```bash
py client.py
# When prompted for server IP, just press Enter (defaults to 127.0.0.1)
# Enter your username: Alice
```

### Step 6: Start the client on PC 2

```bash
py client.py
# When prompted for server IP, type PC 1's IP: 192.168.1.105
# Enter your username: Bob
```

### Step 7: Chat!

On PC 1 (Alice):
```
Bob:Hello from another PC!
```

On PC 2 (Bob) will see:
```
<Alice>: Hello from another PC!
```

### Firewall Fix (if connection fails)

If PC 2 can't connect, the firewall on PC 1 may be blocking port `12347`.

**Windows (run as Admin):**
```bash
netsh advfirewall firewall add rule name="ClassChat" dir=in action=allow protocol=TCP localport=12347
```

**macOS:**
- System Settings → Network → Firewall → Allow incoming connections

**Linux:**
```bash
sudo ufw allow 12347/tcp
```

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
| Connection timed out | Both PCs must be on the **same Wi-Fi / LAN** |
| Firewall blocking | Allow port `12347` through the firewall (see above) |
| Wrong IP entered | Use PC 1's **local IP** (e.g. `192.168.x.x`), not `127.0.0.1` |
| `Ctrl+C` to stop | Press `Ctrl+C` in the server terminal to shut it down |
