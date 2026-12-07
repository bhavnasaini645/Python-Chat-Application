
# PYTHON CHAT APPLICATION
# SERVER PROGRAM

import socket
import threading
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5000

clients = {}
lock = threading.Lock()


def broadcast(message):
    """Send a message to all connected clients."""

    with lock:
        connected_clients = list(clients.keys())

    for client in connected_clients:
        try:
            client.sendall((message + "\n").encode("utf-8"))
        except OSError:
            pass


def handle_client(client_socket, address):

    reader = client_socket.makefile(
        "r", encoding="utf-8"
    )

    name = ""

    try:
        # Receive username
        name_line = reader.readline()

        if not name_line:
            return

        name = name_line.strip()

        if not name:
            return

        with lock:
            clients[client_socket] = name

        print(f"{name} connected from {address}")

        broadcast(f"[SERVER] {name} joined the chat!")

        # Receive messages continuously
        while True:

            message = reader.readline()

            if not message:
                break

            message = message.strip()

            if message.lower() == "/quit":
                break

            if message:
                timestamp = datetime.now().strftime("%H:%M")

                chat_message = (
                    f"[{timestamp}] {name}: {message}"
                )

                print(chat_message)
                broadcast(chat_message)

    except (ConnectionError, OSError):
        print(f"Connection lost: {address}")

    finally:

        with lock:
            clients.pop(client_socket, None)

        try:
            reader.close()
        except OSError:
            pass

        client_socket.close()

        if name:
            print(f"{name} disconnected.")
            broadcast(f"[SERVER] {name} left the chat.")


def start_server():

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((HOST, PORT))
    server.listen()

    print("=" * 40)
    print("       CHAT SERVER STARTED")
    print("=" * 40)
    print(f"Server running on {HOST}:{PORT}")
    print("Waiting for users to connect...\n")

    try:
        while True:

            client_socket, address = server.accept()

            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, address),
                daemon=True
            )

            thread.start()

    except KeyboardInterrupt:
        print("\nServer shutting down...")

    finally:

        with lock:
            connected_clients = list(clients.keys())

        for client in connected_clients:
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            client.close()

        server.close()


if __name__ == "__main__":
    start_server()
