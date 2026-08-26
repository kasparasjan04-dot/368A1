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
import socket
import threading

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_socket.bind(('127.0.0.1', 3333))
addr = ("127.0.0.1", 5555)



def clientKeyEstablishment(addr):

    while True:
        #phase 1
        print("-------enter login information----------")
        username = input("enter the username: ")
        password = input("enter the password: ")

        #1 send first message with the name and the first nonce
        nonce1 = secrets.token_hex(16)
        message1 = f"{username},{nonce1}"
        client_socket.sendto(message1.encode(), addr)





        #2 recieve message 2 with name, public key, second nonce
        rmessage2, dontSave = client_socket.recvfrom(4096)
        #todo: parse the data
        message2 = rmessage2.decode()
        servername, publicKey, nonce2 = message2.split(",")


        #////////////////////3 hash the  recieved public key an dcompare it with the fingerprint if its good 
        # then continue
        #make K, encrypt password+k with the public key and send it out as message 3
        with open('fingerprint.txt', 'r') as f:
            bFingerprint = f.read().strip() #strip jsut in case

        aFingerprint = hashlib.sha1(publicKey.encode()).hexdigest() #need encode() cuz it only accepts bytes

        if (aFingerprint != bFingerprint):
            print("fingerprint missmatch")
            exit()

        K = secrets.token_hex(16)

        #C1 = PKE pk(PW, K)

        message3precursor = f"{password},{K}"

        #convert public key into RSA key object
        RSApublic = RSA.import_key(publicKey.encode()) #maybe later encode it after getting it??

        #make an encryption tool using the public key object so the message could be encrypted
        eTool = PKCS1_OAEP.new(RSApublic) #due to the higher level of security the tool does 
        #not mach the textbook definition of rsa keys and it can only be used to encrypt

        #encrypt message 3 with the tool
        message3 = eTool.encrypt(message3precursor.encode())

        #send message out to server

        client_socket.sendto(message3, addr) #no need to encode since its jsut bites already


        #4 recieve msg 4 with conenction okay or connection failed
        data, dontSave = client_socket.recvfrom(4096)
        if (data.decode() != "Connection Okay" ):
            print(f"\n{data.decode():>60}")
            continue

        print("Connection Okay")


        #ssk = H(K, N1, N2) mkaing the ssk:

        sskPrecursor = f"{K}{nonce1}{nonce2}"

        EsskPrecursor = sskPrecursor.encode()

        SSK = hashlib.sha1(EsskPrecursor).digest() #regfular digest since we wont need this to be human readable it will go straight into the algorythm

        print("connection secure, handshake completed")

        return SSK










#phase 2 encrypted chat:





def clientChat(SSK, addr):

    RC4tool = ARC4.new(SSK)#creating the rc4 encryption and decryption tool
        
    def recieved():
        while True:    
            erMsg, dontSave = client_socket.recvfrom(4096)
            # decode the data with rc4 and the ssk then check the integrity hash
            prerMsg = RC4tool.decrypt(erMsg)
            #finding the hash for the mac
            rMsgBytes = prerMsg[:-20]#skip last 20 bytes thats where the hash lives
            rHash = prerMsg[-20:]#only the last 20 bytes thats where the hash is

            #calcualte the hash:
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
        if msg == "exit":
            print("exiting")

            #maybe send something to server to tell them im exiting
            break

        # add mac before sending h = H(ssk, m) using SHA-1
        
        h = hashlib.sha1(SSK + msgBytes).digest()

        # making the final message before encryption (m || h)
        finalMsg = msgBytes + h #cant use f"{}{}" bc then it woudl convert my msg to a string


        #encrypt the message before sending
        eMsg = RC4tool.encrypt(finalMsg)#no encoding it was already encoded beforhand
        client_socket.sendto(eMsg, addr)


        












if __name__ == "__main__":
    print("Starting client...")

    SSK = clientKeyEstablishment(addr)

    clientChat(SSK, addr)

    