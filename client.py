
# PYTHON CHAT APPLICATION
# CLIENT PROGRAM

import socket
import threading

HOST = "127.0.0.1"
PORT = 5000


def receive_messages(client_socket):

    reader = client_socket.makefile(
        "r", encoding="utf-8"
    )

    try:
        while True:

            message = reader.readline()

            if not message:
                print("\n[SERVER] Connection closed.")
                break

            print(message.rstrip())

    except (ConnectionError, OSError):
        print("\nConnection lost.")

    finally:
        try:
            reader.close()
        except OSError:
            pass


def start_client():

    name = input("Enter your username: ").strip()

    if not name:
        print("Username cannot be empty.")
        return

    client_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:
        client_socket.connect((HOST, PORT))

        client_socket.sendall(
            (name + "\n").encode("utf-8")
        )

        print("\n" + "=" * 40)
        print("       WELCOME TO PYTHON CHAT")
        print("=" * 40)
        print("You are connected!")
        print("Type your message and press Enter.")
        print("Type /quit to leave the chat.\n")

        # Start receiving messages in background
        receive_thread = threading.Thread(
            target=receive_messages,
            args=(client_socket,),
            daemon=True
        )

        receive_thread.start()

        # Send messages
        while True:

            message = input()

            client_socket.sendall(
                (message + "\n").encode("utf-8")
            )

            if message.strip().lower() == "/quit":
                break

    except ConnectionRefusedError:
        print("Error: Start the server first.")

    except (ConnectionError, OSError):
        print("Error: Connection lost.")

    finally:
        client_socket.close()
        print("You have left the chat.")


if __name__ == "__main__":
    start_client()
