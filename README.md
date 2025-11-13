
# Project: DataExchanger
We have to exchange data with medical partners often. Until now the secure way is to meet in person and copy
the data. We want to change that to an application that can be used in Windows/Linux/Mac, encrypts the
data via AES and sends the data to one of our servers. The keys should be exchanged via public key algorithms
(e.g: ECDH or better: an quantum computer save algorithm) and we want to have an additional passkey that
the user has to tell us. On the other side we need a program that is able to receive data from the server and
decrypt it. Both actions might be added to the same program or can be different programs.
For this you may use existing libraries. As the users often are not allowed to install stuff on their computers
and are usually technically challenged, the program that is shared with the user has to be one file (This may be
a different one for different operating systems) without the need of installing additionally stuff. The program
has to be as easy as possible for the user.
Your task would be:
• Check if there is already software we can use for that.
• Describe the process of exchanging data precisely.
• Create a server for managing the communications an their keys, receiving data from the users and offering
us to download the data.
• Writing the program that can be send to the user.
• Writing the program for our side to receive and decrypt the data and manage communications.


**Clone the repository:**
    ```bash
    git clone [https://github.com/your-username/your-project.git](https://github.com/rashed084050/dataexchanger.git)
    cd dataexchanger
    ```
**Install dependencies:**
    This project requires the libraries listed in `requirements.txt`. to install the library use below command
    ```bash
    pip install -r requirements.txt
    ```

## Example update_project.sh
## Update/install a library
    ```
    pip install library_name
    ```

## Automatically refresh the requirements file

    ```
    pip freeze > requirements.txt
    ```

## 1 Create windows, linux, macos Install file from tinkter project
 First you need to install required library to create setup file. for window you need to install
 pyinstaller 
 ```
 pip install pyinstaller
 ```
##  creating a install fiel with console terminal ):
```
pyinstaller your_script_name.py
```

## creating a GUI app install file without the console):
```
pyinstaller --windowed --onefile --icon=icon_name.ico your_script_name.py

OR the shorthand version:

pyinstaller -w -F --icon=icon_name.ico your_script_name.py

```

--windowed (or -w): This tells PyInstaller that your application has a GUI and should not open a
 terminal window to display console output.

--onefile (or -F): This is often used to bundle everything into a single executable 
file (optional, but common).

-- icon : This is use icon that will add for setup file icon


## 2. Using py2app
If you used py2app, this setting is controlled within your setup.py file, usually by setting the plist
 dictionary. You need to ensure that the appropriate macOS setting is configured:

--Find your setup.py file.

--Add or modify the OPTIONS dictionary to include the argv_emulation setting and specify that this is a GUI app:

```
APP = ['your_script_name.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': True,
    # This is the key setting for Tkinter/GUI apps:
    'plist': {
        'CFBundleExecutable': 'your_script_name',
        'CFBundleIdentifier': 'com.yourcompany.yourapp',
        'LSUIElement': True, # Optional: makes it a menubar app (no dock icon)
    },
    'packages': ['tkinter'], # Ensure Tkinter is explicitly included
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)

```

## Run the py2app build command again:

```
python setup.py py2app

```

 