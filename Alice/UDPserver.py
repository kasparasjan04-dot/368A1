# Source - https://stackoverflow.com/a/27893987
# Posted by bsa, modified by community. See post 'Timeline' for change history
# Retrieved 2026-08-11, License - CC BY-SA 3.0

# t = threading.Thread(target=function_name, args=(arg1,), daemon=True)
# t.start()

import hashlib
from Crypto.Cipher import ARC4
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
import secrets
import threading
import socket

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind(('', 5555))

cAddress = None

#phase one key establishment
servername = "Alice"
def serverKeyEstablishment(servername):



    while True:
        #1waiting for the first message from client

        rmessage1, cAddress = server_socket.recvfrom(4096)
        #todo: split into name and first nonce
        message1 = rmessage1.decode()

        rUsername, nonce1 = message1.split(",")
        print(f"recieved nonce1 form {rUsername}")

        #2 send out msg2 with name, public key, second nonce

        nonce2 = secrets.token_hex(16)

        with open('public.pem', 'r') as f:
            publicKey = f.read().strip()

        message2 = f"{servername},{publicKey},{nonce2}"
        server_socket.sendto(message2.encode(), cAddress)




        #3 wait for 3rd message with cleints encrypted password and K
        rmessage3, dontSave = server_socket.recvfrom(4096)
        #todo: decrypt and check if the username and password match 


        with open('private.pem', 'r') as f:
            privateKey = f.read().strip()
        #making the decryption tool
        RSAprivate = RSA.import_key(privateKey.encode())

        dTool = PKCS1_OAEP.new(RSAprivate) #due to the higher level of security the tool does 
        #not mach the textbook definition of rsa keys and it can only be used to decrypt


        #decrypting the message
        message3precursor = dTool.decrypt(rmessage3)
        message3 = message3precursor.decode()
        


        #parsing the message
        password, K = message3.split(",")
        bPassword = password.encode()

        #hashing the recieved password
        rPassword = hashlib.sha1(bPassword).hexdigest()


        #take out the password from storage
        with open('passwords.txt', 'r') as f:
            passwords = f.read().strip()

        username, sPassword = passwords.split(",")

        password = sPassword.strip()



        #4 confirm conenction
        #todo: send out conenction okay in plain text and calculate the session 
        # secret key(ssk)

        #check if passwords match
        if ((rPassword != password) or (rUsername != username.strip()) ):
            print("inccorect pasword or username")
            y = "Connection Failed"
            server_socket.sendto(y.encode(), cAddress)
            continue

        
        print("inccorect pasword")
        z = "Connection Okay"
        server_socket.sendto(z.encode(), cAddress)



        # ssk = H(K, N1, N2) making the ssk:

        sskPrecursor = f"{K}{nonce1}{nonce2}"

        EsskPrecursor = sskPrecursor.encode()

        SSK = hashlib.sha1(EsskPrecursor).digest() #regfular digest since we wont need this to be human readable it will go straight into the algorythm

        print("connection secure, handshake completed")

        return SSK, cAddress




#phase 2



def serverChat(SSK, cAddress):

    RC4tool = ARC4.new(SSK)#creating the rc4 encryption and decryption tool

    def recieved():
        while True:
            erMsg, dontSave = server_socket.recvfrom(4096)
            # need to decrypt the message
            prerMsg = RC4tool.decrypt(erMsg)
            #split the message and the hash
            rMsgBytes = prerMsg[:-20]#skip last 20 bytes thats where the hash lives
            rHash = prerMsg[-20:]#only the last 20 bytes thats where the hash is

            #cauculate the hash
            hCheck = hashlib.sha1(SSK + rMsgBytes).digest()

            #check if hashes match
            if (rHash == hCheck):
                print(f"\n{rMsgBytes.decode():>60}")

            else:
                print("Decryption Error")


    t = threading.Thread(target=recieved, daemon=True)
    t.start()


    while True:

        msg = input()
        msgBytes = msg.encode()

# add mac before sending h = H(ssk, m) using SHA-1
        
        h = hashlib.sha1(SSK + msgBytes).digest()

        # making the final message before encryption (m || h)
        finalMsg = msgBytes + h #cant use f"{}{}" bc then it woudl convert my msg to a string


        #encrypt the message before sending
        eMsg = RC4tool.encrypt(finalMsg)#no encoding it was already encoded beforhand


        server_socket.sendto(eMsg, cAddress)














if __name__ == "__main__":
    print("Starting server...")

    SSK, cAddress = serverKeyEstablishment(servername)

    serverChat(SSK, cAddress)

