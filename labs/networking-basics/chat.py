# A two-person chat over the network. Take turns: the client types first.
#   Server (waits for a friend):  python chat.py
#   Client (calls the friend):    python chat.py <friend's IP address>
import socket
import sys

PORT = 9000  # the door number both sides use

if len(sys.argv) == 1:
    # SERVER: open the door and wait for one friend to knock
    door = socket.socket()
    door.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    door.bind(("0.0.0.0", PORT))  # 0.0.0.0 = every address this laptop has
    door.listen(1)
    print(f"Waiting for a friend on port {PORT} ...")
    line, friend = door.accept()  # a friend connected
    print(f"{friend[0]} connected. Wait for their message.")
    my_turn = False
else:
    # CLIENT: knock on the friend's door (their IP address and the port)
    line = socket.create_connection((sys.argv[1], PORT))
    print("Connected. You type first.")
    my_turn = True

while True:
    if my_turn:
        try:
            text = input("you: ")
        except EOFError:
            break
        line.sendall(text.encode())  # send our message
    else:
        data = line.recv(1024)  # wait for their message
        if not data:
            print("Your friend left.")
            break
        print("friend:", data.decode())
    my_turn = not my_turn

line.close()
