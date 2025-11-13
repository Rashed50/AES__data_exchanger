from cryptography.fernet import Fernet
from tkinter import messagebox
import os

output_file_path = "D:/data_exchanger"

def generate_key_using_fernet():
    """Generates a Fernet key and saves it to a file."""
    # Generate the key
    key = Fernet.generate_key()
    
    # Save the key to a file (e.g., 'filekey.key')
    with open("filekey.key", "wb") as key_file:
        key_file.write(key)
    print("Encryption key generated and saved as 'filekey.key'.")

def load_key():
    """Loads the key from the current directory named 'filekey.key'"""
    return open("filekey.key", "rb").read()

def encrypt_file(file_path):
    """Encrypts the given filename with the provided key."""
    generate_key_using_fernet()
    key = load_key()
    f = Fernet(key)

    file_name = file_path.split('/')[-1]
    
    # Read all file data
    with open(file_path, "rb") as file:
        file_data = file.read()
    
    # Encrypt the data
    encrypted_data = f.encrypt(file_data)
    
    # Write the encrypted data to a new file
    output_dir = output_file_path #  os.getcwd()+"/encrypted_files"
    #output_dir =current_path.join("")
    os.makedirs(output_dir, exist_ok=True)
    encrypted_filename = output_dir +"/"+file_name + ".encrypted"
    with open(encrypted_filename, "wb") as file:
        file.write(encrypted_data)
        
    print(f"File '{file_name}' encrypted successfully to '{encrypted_filename}'.")
    messagebox.showinfo("Success", f"Successfully Done ")
    return encrypted_filename

def decrypt_file(encrypted_filename):
    """Decrypts the given encrypted file with the provided key."""
    key = load_key()
    f = Fernet(key)
    
    # Read the encrypted data
    with open(encrypted_filename, "rb") as file:
        encrypted_data = file.read()
        
    # Decrypt the data
    decrypted_data = f.decrypt(encrypted_data)
    
    # Determine the original filename
    original_filename = encrypted_filename.replace(".encrypted", "tt.txt")
    
    # Write the decrypted data to a new file
    with open(original_filename, "wb") as file:
        file.write(decrypted_data)
        
    print(f"File '{encrypted_filename}' decrypted successfully to '{original_filename}'.")
    return original_filename