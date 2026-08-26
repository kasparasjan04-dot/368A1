# Asymmetric: RSA (Alice's public/private key pair).

# Hashing: SHA-1 (for fingerprints, password storage, session key derivation, and integrity checks).

# Symmetric: RC4 (used with the derived shared key ssk for encrypting message traffic).

# Random bytes: 128-bit random strings (NA, NB, and K).


# import secrets
# from Crypto.Cipher import ARC4, PKCS1_OAEP
from Crypto.PublicKey import RSA
import hashlib

passwd = b"bobsPass"
hPasswd = hashlib.sha1(passwd).hexdigest()

with open('Alice/passwords.txt', 'w') as f:
    f.write(f"Bob,{hPasswd}\n")


key = RSA.generate(2048) #both keys are generated

privateKey = key.export_key() #private key is converted into a usable format
publicKey = key.publickey().export_key() #public separated and converted into a usable format

fingerprint = hashlib.sha1(publicKey).hexdigest()
print(fingerprint)


with open('Alice/private.pem', 'wb') as f:
    f.write(privateKey) #write the private key to alice

with open('Alice/public.pem', 'wb') as f:
    f.write(publicKey) #write the public key to alice


with open('Bob/fingerprint.txt', 'w') as f:
    f.write(fingerprint) #write the fingerprint to bob

print("key stup complete")
