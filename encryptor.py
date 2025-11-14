from lzma import compress
from tkinter import *
import tkinter as tk
from tkinter import filedialog as fd
from tkinter import messagebox,ttk
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import os,mimetypes
from pathlib import Path
from fernet_encryptor import *

from KeyGenerator import create_rsa_and_ecc_certificate,generate_diffie_hellman_shared_key,create_share_key_and_encrypt_file,create_ec_share_key
from KeyGenratorByTinyEC import create_shared_key
import kagglehub




secret_key_value =""
selected_file_path = ""
row_number = 0


# Function to handle the selection change
def receiver_dropdown_selection_changed(event):
    print("Receiver dropdown selection changed")
    # Get the currently selected item from the Combobox
    # selected_item = receiver_key_dropdown.get()
    # messagebox.showinfo("Selection", f"You selected: {selected_item}")



def on_button_click():
    print("Button Clicked!")
    mess = Message(text="Button was clicked!", width=200)
    print("User Name Entered: ", secret_key_value.get()   )


def select_receiver_public_key():
    """
    Checks if a file contains the necessary PEM headers (BEGIN/END).
    Returns True if valid, False otherwise.
    """

    fiel_types = (('PEM files', '*.pem'), ('Certificate files', '*.cer'))
    file_path = fd.askopenfilename(title="Open a file", initialdir='/', filetypes=fiel_types)
    print("Selected file: ", file_path)


    # List of common PEM headers for keys and certificates
    pem_headers = [
        "-----BEGIN PUBLIC KEY-----",
        "-----BEGIN PRIVATE KEY-----",
        "-----BEGIN EC PRIVATE KEY-----",
        "-----BEGIN CERTIFICATE-----",
        "-----BEGIN RSA PRIVATE KEY-----",
    ]

    # Simple check for file existence
    if file_path.endswith(".pem"):
        print(f"File found at {file_path}")
        try:
            # Read the first few lines of the file as text
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read(512)  # Read only the first 512 characters
            # Check if any of the headers are present
            for header in pem_headers:
                if header in content:
                    print(f"✓ File appears to be PEM format (found header: {header[:30]}...)")
                    #global receiver_public_key_path
                    #receiver_public_key_path.set(file_path)
                    return True

            print("X File is NOT recognized as a PEM format (no valid header found).")
            messagebox.showinfo("Selection", f"Invalid PEM format (no valid header found).")
            return False

        except Exception as e:
            print(f"Error reading file: {e}")
            messagebox.showinfo("Selection", f"Invalid File Format")
            return False
    else:
        messagebox.showinfo("Selection", f"File not selected.")
        return False






def select_receiver_public_key2():
    # """Open a file selection dialog and return the path."""
    fiel_types = (('PEM files', '*.pem'), ('Certificate files', '*.cer'))
    file_path = fd.askopenfilename(title="Open a file", initialdir='/', filetypes=fiel_types)
    print("Selected file: ", file_path)

    # display selected file path in a label
    if file_path:
        try:
            file_name = file_path.split('/')[-1]  # get the file name from path
            # Get the extension (mimetypes uses it internally, but using Path is cleaner)
            # path = Path(file_path)

            # Guess the MIME type
            mime_type, encoding = mimetypes.guess_type(file_path)
            print(f"MIME Type: {mime_type}, Encoding: {encoding}")

            # Handle cases where the extension isn't recognized
            if mime_type == 'text/plain' or mime_type == "application/json" or mime_type == "application/xml":

                with open(file_path, 'r') as file:
                    content = file.read()
                    print(" Receiver public key :\n", content[:100])  # Print first 100 characters

            elif mime_type == 'application/pdf':
                print("This is a PDF file. Preview not available in console.")
            elif mime_type == 'image/jpeg' or mime_type == 'image/png':
                print("This is an image file. Preview not available in console.")
            else:
                print("Unknown/Unrecognized Extension")
        except Exception as e:
            print("Error reading file: ", e)

        print("File selected: ", file_path)
        global receiver_public_key_path
        receiver_public_key_path= file_path
    else:
        print("No file selected.")
        messagebox.showinfo("Selection", f"File not selected.")



def select_file_for_encryption():
     # """Open a file selection dialog and return the path."""
    fiel_types = (('Text files', '*.txt'), ('All files', '*.*'))
    file_path = fd.askopenfilename(title="Open a file", initialdir='/', filetypes=fiel_types)
    print("Selected file: ", file_path)

    # display selected file path in a label
    if file_path:
        try:
            file_name = file_path.split('/')[-1] # get the file name from path
            # Get the extension (mimetypes uses it internally, but using Path is cleaner)
            #path = Path(file_path)
            
            # Guess the MIME type
            mime_type, encoding = mimetypes.guess_type(file_path)
            print(f"MIME Type: {mime_type}, Encoding: {encoding}")

            # Handle cases where the extension isn't recognized
            if mime_type == 'text/plain' or mime_type == "application/json" or mime_type == "application/xml":
                 global  selected_file_path
                 selected_file_path = file_path
                 # encrypt_file(file_path)
                 with open(file_path, 'r') as file:
                    content = file.read()
                    print("Selected File :\n", content[:100])  # Print first 100 characters

            elif mime_type == 'application/pdf':
                print("This is a PDF file. Preview not available in console.")
            elif mime_type == 'image/jpeg' or mime_type == 'image/png':
                print("This is an image file. Preview not available in console.")
                              
            else:
                print("Unknown/Unrecognized Extension")


        except Exception as e:
            print("Error reading file: ", e)


        print("File selected: ", file_path)
        selected_file_label = Label(root, text=f"{file_path}", bg='lightblue')
        selected_file_label.grid(row=8, column=0, columnspan=2, padx=10, pady=10)
    else:
        print("No file selected.")

def generate_private_public_key():
    kgs,sender_keys = create_rsa_and_ecc_certificate('sender_certificates')
    kgr, receiver_keys = create_rsa_and_ecc_certificate('receiver_certificates')
    messagebox.showinfo('Success','Successfully generated Keys')
   
def star_file_encryption_processing():
    global selected_file_path
    print(f"Receiver Public Key Path:{receiver_public_key_path} \n Selected file path {selected_file_path}")
    secret_key = ""+secret_key_value.get() # get user inputed secret key
    #create_ec_share_key(receiver_public_key_path,selected_file_path,secret_key)
    create_share_key_and_encrypt_file(receiver_public_key_path,selected_file_path,secret_key)


def design_user_interface():
    # create root window

    global  root
    root = Tk()
    root.title("Home Screen")
    root.geometry("500x500")  # set window size width x height
    root.configure(bg='lightblue')  # set background color


    # adding menu bar in root window
    # new item in menu bar labelled as 'New'
    # adding more items in the menu bar
    menu = Menu(root, background='red', bg='grey', fg='black')
    item = Menu(menu)
    item.add_command(label='New')
    menu.add_cascade(label='File', menu=item)

    edit_items = Menu(menu)
    edit_items.add_command(label='Undo')
    edit_items.add_command(label='Redo')
    menu.add_cascade(label='Edit', menu=edit_items)
    root.config(menu=menu)

    # create a label
    # app_title_lbl = Label(root, text="Data Exchanger Application", font=("Helvetica", 16), bg='lightblue')
    # app_title_lbl.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    #app_title_lbl.grid(row=0, column=0, columnspan=2, padx=10, pady=10)

    # Frame of fixed size

    app_title_frame = tk.Frame(root, width=500, height=30,bg='lightblue')
    app_title_frame.grid(row=0, columnspan=2, padx=10, pady=10)
    # Label within the frame placed at center
    app_title_lbl = tk.Label(app_title_frame, text="Data Exchanger(SENDER) Application",bg='lightblue',
                      fg="green", font=("Arial", 14, "bold"))
    app_title_lbl.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    # Certificate Creator Button
    global row_number
    row_number += 2
    cert_create_btn = Button(root, text="Generate Certificate", font=("Arial", 12, "bold"), command=generate_private_public_key)
    cert_create_btn.grid(row=row_number, column=0, columnspan=2, padx=10, pady=10)

    # choose receiver public key
    row_number += 1
    receiver_public_key_selector_btn = Button(root, text="Choose Receiver Public Key",font=("Arial", 12, "bold"), command=select_receiver_public_key)
    receiver_public_key_selector_btn.grid(row=row_number, column=0, columnspan=2, padx=10, pady=10)
    #receiver_public_key_selector_btn.place(relx=0.5, rely=0.5, anchor="center")

    global  receiver_public_key_path


    row_number += 1
    receiver_public_key_path = " "
    receiver_public_key_path_lbl = tk.Label(root, text=receiver_public_key_path,bg='lightblue',fg="black")
    receiver_public_key_path_lbl.grid(row=row_number, column=0, columnspan=2, padx=10, pady=10)
    # receiver_public_key_lbl.place(relx=0.5, rely=0.5, anchor="center")



    # adding dropdown label
    # receiver_key_label = Label(root, text="Receiver Key:", bg='lightblue')
    # receiver_key_label.grid(row=1, column=0)
    # # Tkinter variable to hold the currently selected value
    # selected_option = tk.StringVar()
    # # 2. Define the list of options
    # options_list = ["Receiver Public Key-1","Receiver Public Key-2","Receiver Public Key-3","Receiver Public Key-4"]
    # # 3. Create the Combobox (Dropdown Menu)
    # # We use ttk.Combobox for a modern look
    # global  receiver_key_dropdown
    # receiver_key_dropdown = ttk.Combobox(
    #     root,
    #     textvariable=selected_option,
    #     values=options_list,
    #     state='readonly' # Makes it a true dropdown (prevents typing)
    # )
    #
    # # 4. Set a default value (optional)
    # receiver_key_dropdown.set("Choose an Option")
    # # 5. Bind the function to the selection event
    # # '<<ComboboxSelected>>' is the standard event for a selection change
    # receiver_key_dropdown.bind('<<ComboboxSelected>>', receiver_dropdown_selection_changed)
    # # 6. Place the widget in the window
    # receiver_key_dropdown.grid(row=1, column=1)


    # adding input field
    row_number +=1
    secret_key_label = Label(root, text="Secret Key:", bg='lightblue',font=("Arial", 13, "bold"))
    secret_key_label.grid(row=row_number, column=0)
    global secret_key_value
    secret_key_value = Entry(root,width=30,font=("Arial", 13, "bold"))
    row_number += 1
    secret_key_value.grid(row=row_number, column=0)

    # file selector button
    row_number += 2
    file_selector_btn = Button(root, text="Choose File For Encryption", font=("Arial", 12, "bold"), command=select_file_for_encryption)
    file_selector_btn.grid(row=row_number, column=0, columnspan=2, padx=10, pady=10)

    # Encryption Button
    row_number += 2
    encryptor_btn = Button(root, text="Create Share Key and Compare", font=("Arial", 12, "bold"), command=star_file_encryption_processing)
    encryptor_btn.grid(row=row_number, column=0, columnspan=2, padx=10, pady=10)





    # output_file_path_label = Label(root, text="Output Path is  "+output_file_path,  bg='lightblue')
    # output_file_path_label.grid(row=6, column=0 , columnspan=2, padx=10, pady=10)
    # file_selector_btn = Button(root, text= "Select File for Encryption", command= select_file_for_encryption)
    # file_selector_btn.grid(row=6, column=1, pady=5)
    #
    # decypted_file_selector_btn = Button(root, text="Select Encrypted File for Decryption", font=("Arial", 12, "bold"), command= lambda: decrypt_file(fd.askopenfilename(title="Open a file", initialdir='/', filetypes=(('Encrypted files', '*.encrypted'), ('All files', '*.*')))) )
    # decypted_file_selector_btn .grid(row=7, column=2, columnspan=2, pady=5)


    # show_btn = Button(root, text="Show", command= on_button_click )
    # show_btn.grid(row=7, column=3, columnspan=2, pady=5)



    root.mainloop()# added to  the window # start the GUI event loop

if __name__ == '__main__':

    design_user_interface()
    #create_ec_share_key()
    # kgs,sender_keys = create_rsa_and_ecc_certificate('sender_certificates')
    # kgr, receiver_keys = create_rsa_and_ecc_certificate('receiver_certificates')







