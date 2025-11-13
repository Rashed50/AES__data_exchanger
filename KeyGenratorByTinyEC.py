from tinyec import  registry
import secrets

curve = registry.get_curve('brainpoolP256r1')


def create_sender_shared_key():
    sender_private_key = secrets.randbelow(curve.field.n)
    sender_public_key = sender_private_key * curve.g
    print(f"Sender private key:\n {sender_private_key} \n sender public key: {sender_public_key}")
    print(f"after compress Sender public key:\n {compress_public_key(sender_public_key)}")
    return sender_private_key, sender_public_key



def create_receiver_shared_key():
    receiver_private_key = secrets.randbelow(curve.field.n)
    receiver_public_key = receiver_private_key * curve.g
    return receiver_private_key, receiver_public_key

# It is used in Elliptic Curve Cryptography (ECC) to reduce the size of a public key
# An Elliptic Curve Public Key (PK) is fundamentally a point(x and y coordinate) on a specific curve.
def compress_public_key(public_key):
    return hex(public_key.x) + hex(public_key.y % 2)[2:]



def create_shared_key():
    sender_priv_key, sender_pub_key =  create_sender_shared_key()
    rec_priv_key,rec_pub_key = create_receiver_shared_key()
    sender_shared_key = sender_priv_key * rec_pub_key
    receiver_shared_key = rec_priv_key * sender_pub_key
    print(f"Sender shared key:\n {sender_shared_key} \nreceiver shared key:\n {receiver_shared_key}" )
    print(f"Sender and receiver shared key are same :   {sender_shared_key == receiver_shared_key}")



