import os
from tkinter import messagebox

from cryptography.hazmat.primitives.asymmetric import rsa, ec,dh
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.kdf.hkdf import HKDF # for dh
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

import base64

from dataexchanger.fernet_encryptor import output_file_path

# --- 1. SETUP CONSTANTS ---
# Use a highly secure, NIST-recommended elliptic curve
CURVE = ec.SECP256R1 # ec.SECP384R1()
# Use a strong hash algorithm for the Key Derivation Function (HKDF)
ALGORITHM = hashes.SHA256()
# The desired length of the final symmetric key (32 bytes = 256 bits for AES-256)
AES_KEY_LENGTH = 32
OUTPUT_FILE_PATH = "D:/data_exchanger"

# Creates the directory
os.makedirs(OUTPUT_FILE_PATH, exist_ok=True)

class KeyGenerator:
    def __init__(self):
        self.backend = default_backend()

    def generate_rsa_keypair(self, key_size=2048, password=None):
        """
        Generate RSA key pair and return both keys

        Args:
            key_size: 1024, 2048, 3072, 4096
            password: Optional password for private key encryption
        """
        print(f"Generating RSA-{key_size} key pair...")

        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=self.backend
        )

        # Get public key
        public_key = private_key.public_key()

        # Serialize keys
        private_pem = self._serialize_private_key(private_key, password)
        public_pem = self._serialize_public_key(public_key)

        key_info = {
            'private_key': private_key,
            'public_key': public_key,
            'private_pem': private_pem,
            'public_pem': public_pem,
            'key_size': key_size,
            'algorithm': 'RSA'
        }

        print("✓ RSA key pair generated successfully")
        return key_info

    def generate_ecc_keypair(self, curve=ec.SECP256R1(), password=None):
        """
        Generate ECC (Elliptic Curve Cryptography) key pair

        Args:
            curve: ec.SECP256R1(), ec.SECP384R1(), ec.SECP521R1()
            password: Optional password for private key encryption
        """
        curve_name = curve.name
        print(f"Generating ECC key pair ({curve_name})...")

        # Generate private key
        private_key = ec.generate_private_key(curve, self.backend)

        # Get public key
        public_key = private_key.public_key()


        # Serialize keys
        private_pem = self._serialize_private_key(private_key, password)
        print(f'ecc public key is {private_pem}')
        public_pem = self._serialize_public_key(public_key)

        key_info = {
            'private_key': private_key,
            'public_key': public_key,
            'private_pem': private_pem,
            'public_pem': public_pem,
            'curve': curve_name,
            'algorithm': 'ECC'
        }

        print(f"✓ ECC key pair ({curve_name}) generated successfully")
        return key_info


    def _serialize_private_key(self, private_key, password=None):
        """Serialize private key to PEM format"""
        if password:
            # Encrypt private key with password
            encryption_algorithm = serialization.BestAvailableEncryption(password.encode())
        else:
            # No encryption
            encryption_algorithm = serialization.NoEncryption()

        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=encryption_algorithm
        )

        return private_pem

    def _serialize_public_key(self, public_key):
        """Serialize public key to PEM format"""
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        return public_pem

    def save_keys_to_files(self, key_info, base_filename, password=None):
        """Save keys to files"""
        # Save private key
        print('base file name is \n',base_filename)
        private_filename = f"{base_filename}_private.pem"
        with open(private_filename, 'wb') as f:
            f.write(key_info['private_pem'])

        # Save public key
        public_filename = f"{base_filename}_public.pem"
        with open(public_filename, 'wb') as f:
            f.write(key_info['public_pem'])

        print(f"✓ Private key saved to: {private_filename}")
        print(f"✓ Public key saved to: {public_filename}")

        return private_filename, public_filename

    def load_private_key(self, filename, password=None):
        """Load private key from file"""
        with open(filename, 'rb') as f:
            private_key = serialization.load_pem_private_key(
                f.read(),
                password=password.encode() if password else None,
                backend=self.backend
            )
        print(f"✓ Private key loaded from: {filename}")
        return private_key

    def load_public_key(self, filename):
        """Load public key from file"""
        with open(filename, 'rb') as f:
            public_key = serialization.load_pem_public_key(
                f.read(),
                backend=self.backend
            )
        print(f"✓ Public key loaded from: {filename}")
        return public_key


def generate_diffie_hellman_shared_key():

        parameters = dh.generate_parameters(generator=2, key_size=2048)
        # Generate a private key for use in the exchange.
        server_private_key = parameters.generate_private_key()
        print(f'diffie_hellman private key is {server_private_key}')

        # In a real handshake the peer is a remote client. For this
        # example we'll generate another local private key though. Note that in
        # a DH handshake both peers must agree on a common set of parameters.
        peer_private_key = parameters.generate_private_key()
        shared_key = server_private_key.exchange(peer_private_key.public_key())
        # Perform key derivation.
        derived_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=b'handshake data',
        ).derive(shared_key)
        # And now we can demonstrate that the handshake performed in the
        # opposite direction gives the same final value
        same_shared_key = peer_private_key.exchange(
            server_private_key.public_key()
        )
        same_derived_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=b'handshake data',
        ).derive(same_shared_key)

        print(f" diffie_hellman same shared key is  {derived_key == same_derived_key}")

        return shared_key


def create_rsa_and_ecc_certificate(folder_name):
    kg = KeyGenerator()

    print("=" * 50)
    print("KEY GENERATION EXAMPLES")
    print("=" * 50)
    current_dir = os.getcwd()
    output_base_path = os.path.join(current_dir, folder_name)
    os.makedirs(output_base_path, exist_ok=True)

    # Example 1: Generate RSA keys without password
    #print("\n1. Generating RSA-2048 keys (no password)...")
    # rsa_keys = kg.generate_rsa_keypair(2048)
    # kg.save_keys_to_files(rsa_keys, output_base_path+"/"+"rsa_key")

    # Example 2: Generate RSA keys with password
    #print("\n2. Generating RSA-4096 keys (with password)...")
    # rsa_encrypted = kg.generate_rsa_keypair(4096, "my_strong_password")
    # kg.save_keys_to_files(rsa_encrypted,  output_base_path+"/"+"rsa_encrypted_key")

    # Example 3: Generate ECC keys
    print("\n3. Generating ECC keys (SECP256R1)...")
    # ecc_keys = kg.generate_ecc_keypair(ec.SECP256R1())
    # kg.save_keys_to_files(ecc_keys,  output_base_path+"/"+"ecc_key")

    # Example 4: Generate different ECC curves
    print("\n4. Generating ECC keys (SECP384R1)...")
    ecc_keys_384 = kg.generate_ecc_keypair(ec.SECP384R1())
    print('ec keys \n ',ecc_keys_384)
    kg.save_keys_to_files(ecc_keys_384,  output_base_path+"/"+"ecc_key_384")


    return kg, ecc_keys_384


def get_sender_private_public_key(folder_name):
    kg,sender_keys = create_rsa_and_ecc_certificate(folder_name)



def load_sender_key_from_file(file_path, is_private=False, password=None):
    """Loads a public or private key from a PEM file."""
    try:
        with open(file_path, "rb") as key_file:
            key_data = key_file.read()

            if is_private:
                # Load private key (needs password if encrypted)
                print("This is private key")
                return serialization.load_pem_private_key(
                    key_data,
                    password=password,
                )
            else:
                # Load public key
                print("This is public key")
                return serialization.load_pem_public_key(key_data)

    except FileNotFoundError:
        print(f"ERROR: Key file not found at path: {file_path}")
    except ValueError as e:
        # This catches errors like bad passwords or invalid PEM format
        print(f"ERROR: Failed to load key. Check password or file format: {e}")
    except Exception as e:
        print(f"An unexpected error occurred while loading key: {e}")
    return None

####################################################
#### Create EC shared key #########################
####################################################

def derive_symmetric_key(shared_key_material,aes_password:str):
    """
    Stretches the raw ECDH shared secret into a strong, symmetric AES key
    using the HKDF Key Derivation Function.
    """
    # The salt and info parameters should ideally be unique to the transaction
    # but using 'None' and a fixed 'info' is sufficient for demonstration.
    pass_byte = bytes(aes_password, "utf-8")
    derived_key = HKDF(
        algorithm=ALGORITHM,
        length=AES_KEY_LENGTH,
        salt=None,
        info=pass_byte # this is secret key that have to be same for sender and reciever
    ).derive(shared_key_material)

    return derived_key


def derive_symmetric_key2(shared_key_material, info_purpose: bytes) -> bytes:
    """
    Stretches the raw ECDH shared secret into a strong, symmetric key
    using HKDF. The 'info_purpose' parameter is critical for Key Separation.
    """
    derived_key = HKDF(
        algorithm=ALGORITHM,
        length=AES_KEY_LENGTH,
        salt=None,
        # Use a unique info string for each purpose (AES vs. HMAC)
        info=info_purpose,
    ).derive(shared_key_material)

    return derived_key


def encrypt_file_using_shared_key(file_path,shared_secret_key):
    """
        Encrypts a file using AES-256-GCM with the shared secret key.

        The output file format will be: [Nonce (12 bytes) | Ciphertext | Tag (16 bytes)]
        """

    # --- CONSTANTS ---
    # AES-GCM requires a 96-bit (12-byte) Nonce (IV)
    NONCE_LENGTH = 12
    # File paths for demonstration
    INPUT_FILE = "requirements.txt"
    ENCRYPTED_FILE = "encrypted_document.bin"

    original_file_name = file_path.split('/')[-1]
    # 1. Generate a unique Nonce (IV)
    nonce = os.urandom(NONCE_LENGTH)

    # Setup the AES-256-GCM cipher
    cipher = Cipher(
        algorithms.AES(shared_secret_key),
        modes.GCM(nonce),
        backend=default_backend()
    )
    encryptor = cipher.encryptor()

    # Read the data to encrypt
    with open(file_path, 'rb') as f:
        plaintext = f.read()

    # 2. Encrypt the data
    ciphertext = encryptor.update(plaintext) + encryptor.finalize()

    # Get the Authentication Tag (used for integrity check on decryption)
    tag = encryptor.tag

    # 3. Package the output (Nonce + Ciphertext + Tag)
    # The receiver MUST have all three to decrypt and verify the data.
    encrypted_data = nonce + ciphertext + tag

    output_path = os.path.join(OUTPUT_FILE_PATH, original_file_name)
    print(f"Encrypting {original_file_name}...")
    # Write the packaged data to the output file
    with open(output_path, 'wb') as f:
        f.write(encrypted_data)

    print("-" * 50)
    print(f"✓ Encryption successful. File saved to: {output_path}")
    print(f"   Total encrypted size: {len(encrypted_data)} bytes")
    print(f"   Nonce length: {len(nonce)} bytes")
    print(f"   Ciphertext length: {len(ciphertext)} bytes")
    print(f"   Tag length: {len(tag)} bytes")
    print("-" * 50)
    return nonce, tag, ciphertext


def create_share_key_and_encrypt_file(receiver_public_key_path,encryption_file_path,secret_key):
    print("\n1. Generating ECC shared key...")

    # --- 2. PRIVATE AND PUBLIC KEY GENERATION  (Prerequisite) ---
    base_path = os.getcwd()
    #CURVE = ec.SECP256R1()

    #SENDER KEYS
    file_path =  os.path.join(base_path, "sender_certificates")
    sender_private_key = load_sender_key_from_file(file_path+"/"+"ecc_key_384_private.pem",True)
    sender_public_key = load_sender_key_from_file(file_path+"/"+"ecc_key_384_public.pem",False)
    print(f"sender's Curve: {CURVE.name} and public key: {sender_public_key}")

    # RECEIVER KEYS
    file_path = os.path.join(base_path, "receiver_certificates")
    bob_private_key = load_sender_key_from_file(file_path + "/" + "ecc_key_384_private.pem",True)
    receiver_public_key = load_sender_key_from_file(file_path + "/" + "ecc_key_384_public.pem",False)

    print(f"RECEIVER's Curve: {CURVE.name} and public key: {receiver_public_key}")

    # --- 3. SENDER'S CALCULATION ---
    print("\n--- Sender calculates the shared secret key ---")

    # Sender uses his Private Key and Receiver's Public Key
    # The exchange() method performs the core ECDH math.
    sender_shared_key_material = sender_private_key.exchange(ec.ECDH(), receiver_public_key)


    # Sender runs the key material through the KDF
    sender_symmetric_aes_key = derive_symmetric_key(sender_shared_key_material,secret_key)
    print(f"Sender's Derived AES Key (Hex): {sender_symmetric_aes_key.hex()}")

    # encrypt file
    encrypt_file_using_shared_key(encryption_file_path,sender_symmetric_aes_key)
    messagebox.showinfo("Success", f"Encryption successfully done and Shared key is \n {sender_symmetric_aes_key.hex()}")


    # --- 4. RECEIVER'S CALCULATION ---
    print("\n--- RECEIVER calculates the shared secret key ---")

    # RECEIVER uses his Private Key and SENDER's Public Key
    # This performs the same ECDH math, resulting in the same raw material.
    receiver_shared_key_material = bob_private_key.exchange(ec.ECDH(), receiver_public_key)

    # RECEIVER runs the key material through the KDF
    receiver_symmetric_aes_key = derive_symmetric_key(receiver_shared_key_material,secret_key)

    print(f"RECEIVER's Derived AES Key (Hex): {receiver_symmetric_aes_key.hex()}")

    # --- 5. VERIFICATION ---
    print("\n--- Verification ---")

    if sender_symmetric_aes_key == receiver_symmetric_aes_key:
        print("SUCCESS: The symmetric keys match!")
        print(f"The shared secret key is: {receiver_symmetric_aes_key.hex()}")
        # This key can now be used for AES encryption/decryption of the file
    else:
        print("FAILURE: Keys do not match. Check curve and key derivation function settings.")



def create_ec_share_key(receiver_public_key_path,encryption_file_path,secret_key):
    print("\n1. Generating ECC shared key...")

    # --- 2. KEY GENERATION (Prerequisite) ---

    # Alice generates her key pair (Private key must remain secret!)
    base_path = os.getcwd()

    #CURVE = ec.SECP384R1()
    # alice_private_key = ec.generate_private_key(CURVE)
    # alice_public_key = alice_private_key.public_key()
    file_path =  os.path.join(base_path, "sender_certificates")
    alice_private_key = load_sender_key_from_file(file_path+"/"+"ecc_key_384_private.pem",True)
    alice_public_key = load_sender_key_from_file(file_path+"/"+"ecc_key_384_public.pem",False)



    print(f"Alice's Curve: {CURVE.name} and public key: {alice_public_key}")

    # Bob generates his key pair
    # bob_private_key = ec.generate_private_key(CURVE)
    # bob_public_key = bob_private_key.public_key()

    file_path = os.path.join(base_path, "receiver_certificates")
    bob_private_key = load_sender_key_from_file(file_path + "/" + "ecc_key_384_private.pem",True)
    # file_path + "/" + "ecc_key_384_public.pem"
    bob_public_key = load_sender_key_from_file(file_path + "/" + "ecc_key_384_public.pem",False)

    print(f"Bob's Curve: {CURVE.name} and public key: {bob_public_key}")

    # --- 3. ALICE'S CALCULATION ---
    print("\n--- Alice calculates the shared secret key ---")

    # Alice uses her Private Key and Bob's Public Key
    # The exchange() method performs the core ECDH math.
    alice_shared_key_material = alice_private_key.exchange(ec.ECDH(), bob_public_key)

    # Alice runs the key material through the KDF
    alice_symmetric_aes_key = derive_symmetric_key(alice_shared_key_material,secret_key)
    print(f"Alice's Derived AES Key (Hex): {alice_symmetric_aes_key.hex()}")

    # encrypt file
    encrypt_file_using_shared_key(encryption_file_path,alice_symmetric_aes_key)

    # --- 4. BOB'S CALCULATION ---

    print("\n--- Bob calculates the shared secret key ---")

    # Bob uses his Private Key and Alice's Public Key
    # This performs the same ECDH math, resulting in the same raw material.
    bob_shared_key_material = bob_private_key.exchange(ec.ECDH(), alice_public_key)

    # Bob runs the key material through the KDF
    bob_symmetric_aes_key = derive_symmetric_key(bob_shared_key_material,secret_key)

    print(f"Bob's Derived AES Key (Hex): {bob_symmetric_aes_key.hex()}")

    # --- 5. VERIFICATION ---

    print("\n--- Verification ---")

    if alice_symmetric_aes_key == bob_symmetric_aes_key:
        print("SUCCESS: The symmetric keys match!")
        print(f"The shared secret key is: {bob_symmetric_aes_key.hex()}")
        # This key can now be used for AES encryption/decryption of the file
    else:
        print("FAILURE: Keys do not match. Check curve and key derivation function settings.")











