# A two-person chat over the network. Take turns: User 2 types first.
#   User 1 (server, waits):     python chat.py
#   User 2 (client, connects):  python chat.py <User 1's IP address>
import socket
import sys

PORT = 9000  # the door number both sides use

if len(sys.argv) == 1:
    # USER 1 = SERVER: open the door and wait for User 2 to knock
    door = socket.socket()
    door.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    door.bind(("0.0.0.0", PORT))  # 0.0.0.0 = every address this laptop has
    door.listen(1)
    print(f"User 1: waiting on port {PORT} ...")
    door.settimeout(1)  # check every second, so Ctrl + C works while waiting
    while True:
        try:
            line, address = door.accept()  # User 2 connected
            break
        except socket.timeout:
            continue
        except KeyboardInterrupt:
            print("\nBye.")
            sys.exit()
    line.settimeout(None)
    print(f"User 2 connected from {address[0]}.")
    me, other, my_turn = "User 1", "User 2", False
else:
    # USER 2 = CLIENT: knock on User 1's door (IP address and port)
    line = socket.create_connection((sys.argv[1], PORT))
    print(f"Connected to User 1 at {sys.argv[1]}.")
    me, other, my_turn = "User 2", "User 1", True

try:
    while True:
        if my_turn:
            try:
                text = input(f"{me}: ")
            except EOFError:
                break
            line.sendall(text.encode())  # send a message
        else:
            data = line.recv(1024)  # wait for a message
            if not data:
                print(f"{other} left.")
                break
            print(f"{other}: {data.decode()}")
        my_turn = not my_turn

except KeyboardInterrupt:
    print("\nBye.")

line.close()
