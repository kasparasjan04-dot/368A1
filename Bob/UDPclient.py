# Source - https://stackoverflow.com/a/27893987
# Posted by bsa, modified by community. See post 'Timeline' for change history
# Retrieved 2026-08-11, License - CC BY-SA 3.0


# t = threading.Thread(target=function_name, args=(arg1,), daemon=True)
# t.start()


import socket
import threading

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_socket.bind(('127.0.0.1', 3333))
client_socket.settimeout(300.0)
addr = ("127.0.0.1", 12000)


def recieved():
    global addr
    while True:    
        data, addr = client_socket.recvfrom(1024)
        print(f"\n{data.decode():>60}")

t = threading.Thread(target=recieved, daemon=True)
sAddress = None
t.start()

while True:
    message = input()
    client_socket.sendto(message.encode(), addr)
