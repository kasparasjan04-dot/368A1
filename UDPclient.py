# Source - https://stackoverflow.com/a/27893987
# Posted by bsa, modified by community. See post 'Timeline' for change history
# Retrieved 2026-08-11, License - CC BY-SA 3.0

import time
import socket

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_socket.settimeout(300.0)
addr = ("127.0.0.1", 12000)

start = time.time()

while True:
    message = input("enter message: ")
    client_socket.sendto(message.encode(), addr)
    data, server = client_socket.recvfrom(1024)
    print(data.decode())





    # try:
    #     data, server = client_socket.recvfrom(1024)
    #     end = time.time()
    #     elapsed = end - start
    #     print(f'{data} {pings} {elapsed}')
    # except socket.timeout:
    #     print('REQUEST TIMED OUT')
