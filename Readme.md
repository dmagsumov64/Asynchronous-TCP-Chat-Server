# Async TCP Chat Server

Asynchronous TCP Chat Server built with Python's `asyncio` and `socket`.

## Features
- Real-time messaging between multiple clients
- Broadcast messages to all connected clients
- Automatic detection and removal of disconnected clients
- Graceful server shutdown with client notification
- Support for `/quit` command

## Requirements
- Python 3.11 or higher

## How to Run

### 1. Start the server
Open terminal in project folder and run:
py server.py

### 2. Start a client (in a separate terminal)
py client.py

text

### 3. Chat
Type your name, then start messaging. Use `/quit` to exit.

### 4. Stop the server
Press `Ctrl+C` in the server terminal. All clients will receive a shutdown notification.

## Academic Context
This project was developed as part of the "Computer Network Architecture" coursework.

**Topic:** Asynchronous TCP Chat Server with asyncio and socket: Real-time Messaging, Disconnection Handling, and Graceful Shutdown