# Source - https://stackoverflow.com/a/27893987
# Posted by bsa, modified by community. See post 'Timeline' for change history
# Retrieved 2026-08-11, License - CC BY-SA 3.0

# t = threading.Thread(target=function_name, args=(arg1,), daemon=True)
# t.start()


import threading
import socket

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind(('', 5555))

cAddress = None


def recieved():
    global cAddress
    while True:git
        message, cAddress = server_socket.recvfrom(1024)
        print(f"\n{message.decode():>60}")


t = threading.Thread(target=recieved, daemon=True)
t.start()


while True:

    x = input()
    if cAddress != None:
        server_socket.sendto(x.encode(), cAddress)
    else:
        print("client has not made connection!")
