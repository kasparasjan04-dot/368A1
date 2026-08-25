# Asymmetric: RSA (Alice's public/private key pair).

# Hashing: SHA-1 (for fingerprints, password storage, session key derivation, and integrity checks).

# Symmetric: RC4 (used with the derived shared key ssk for encrypting message traffic).

# Random bytes: 128-bit random strings (NA, NB, and K).


# import secrets
# from Crypto.Cipher import ARC4, PKCS1_OAEP
from Crypto.PublicKey import RSA
import hashlib


key = RSA.generate(2048) #both keys are generated

privateKey = key.export_key() #private key is converted into a usable format
publicKey = key.publickey().export_key() #public separated and converted into a usable format

fingerprint = hashlib.sha1(publicKey).hexdigest()
print(fingerprint)