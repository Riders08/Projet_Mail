#!/usr/bin/python3

# Module: recvlib.py
# Copyright: University of Bordeaux, France (2023).

import sys
import socket
import base64
import ssl
import email

###############################################
###                DEFAULT                  ###
###############################################

DOMAIN = "pouet.com"
TIMEOUT = 2
MAXLINE = 1024

###############################################
###           FONCTIONS AUTRES              ###
###############################################

def display_response(ans, verbose):
    if (verbose):
        print(f"Reception: {ans}")
        
###############################################
###               POP3/CLIENT               ###
###############################################


def pop3_connect(host, port, secure, verbose):
    """
    Connects to the POP3 server.

    Parameters:
        - host (str): The address of the POP3 server.
        - port (int): The port of the POP3 server.
        - secure (bool): Indicates whether the connection should be secure.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - s (socket): The socket connected to the POP3 server.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        s.connect((host,port))
        if(secure==True):
            context = ssl.create_default_context()
            s= context.wrap_socket(s, server_hostname=host)
            if (verbose==True):
                debug= s.recv(MAXLINE).decode("utf-8")
                print("[Success]: ")
                print(debug)
        else:
            if(verbose==True):
                debug= s.recv(MAXLINE).decode("utf-8")
                print("[Failed]:")
                print(debug)
        return s
    except Exception as e:
        print(f"Error POP3 connection: {e}")

###############################################

def pop3_auth(s, login, password, verbose):
    """
    Authenticates the client with the POP3 server using the provided login information.

    Parameters:
        - s (socket): The socket connected to the POP3 server.
        - login (str): The username for authentication.
        - password (str): The password for authentication.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if authentication is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    try:
        ans = s.recv(MAXLINE).decode("utf-8")
        if (verbose==True):
            print(f"Reception: {ans}")

        s.sendall(f"USER {login}\r\n".encode("utf-8"))
        ans = s.recv(MAXLINE).decode("utf-8")
        display_response(ans,verbose)

        s.sendall(f"PASS {password}\r\n".encode("utf-8"))
        ans = s.recv(MAXLINE).decode("utf-8")
        display_response(ans,verbose)

        if ans.startswith("+OK"):
            ok = True
            if (verbose==True):
                print("Authentication Réussi.")
        else:
            if (verbose==True):
                print("Authentication Fausse.")
                
        return ok, ans
    except Exception as e:
        print(f"Error POP3 Authentification: {e}")

###############################################

def pop3_noop(s, verbose):
    """
    Sends the NOOP command to the POP3 server.

    Parameters:
        - s (socket): The socket connected to the POP3 server.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    try:
        s.sendall("NOOP\r\n".encode("utf-8"))
        
        ans=s.recv(MAXLINE).decode("utf-8")
        display_response(ans,verbose)
        
        if ans.startswith("+OK"):
            ok = True
            if(verbose==True):
                print("command NOOP success!")
        else:
            if(verbose==True):
                print("command NOOP failed!")
        return ok, ans
    except Exception as e:
        print(f"Error POP3 NOOP: {e}")

###############################################

def pop3_stat(s, verbose):
    """
    Sends the STAT command to the POP3 server.

    Parameters:
        - s (socket): The socket connected to the POP3 server.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    try:
        s.sendall("STAT\r\n".encode("utf-8"))
        ans=s.recv(MAXLINE).decode("utf-8")
        display_response(ans,verbose)
        
        if ans.startswith("+OK"):
            ok=True
            if(verbose==True):
                print("STAT success!")
        else:
            if(verbose==True):
                print("STAT failed!")
        return ok, ans
    except Exception as e:
        print(f"Error POP3 STAT: {e}")

###############################################

def pop3_list(s, verbose):
    """
    Sends the LIST command to the POP3 server.

    Parameters:
        - s (socket): The socket connected to the POP3 server.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
        - info (str): List information.
    """
    ok = False
    ans = ""
    info = ""
    try:
        s.sendall("LIST\r\n".encode("utf-8"))
        ans=s.recv(MAXLINE).decode("utf-8")
        display_response(ans,verbose)
        
        if ans.startswith("+OK"):
            if(verbose==True):
                print("LIST success!")
                list_informations = ans.split('\n')
                info = [] 
                for element in list_informations:
                    if(element):
                        info.append(element.split())
                if (verbose==True):
                    print("List information:")
                    for i, j in info:
                        print(f"Message {i}:{j}")
            ok = True
        else:
            if(verbose==True):
                print("LIST failed!")
        return ok, ans, info
    except Exception as e:
        print(f"Error POP3 LIST information: {e}")

###############################################

def pop3_retr(s, rank, verbose):
    """
    Sends the RETR command to the POP3 server to retrieve a message.

    Parameters:
        - s (socket): The socket connected to the POP3 server.
        - rank (int): The rank of the message to retrieve.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
        - msg (email.message.Message): Retrieved message.
    """
    ok = False
    ans = ""
    msg = None
    try:
        s.sendall(f"RETR {rank}\r\n".encode("utf-8"))
        ans=s.recv(MAXLINE).decode("utf-8")
        display_response(ans,verbose)
        
        if ans.startswith("+OK"):
            if(verbose==True):
                print("RETR success!")
            try:
                msg=email.message_from_string(ans)
                ok=True
            except Exception as e:
                print(f"failed email message: {e}")
        else:
            if(verbose==True):
                print("RETR failed!")
        return ok, ans, msg
    except Exception as e:
        print(f"Error POP3 RETR: {e}")

###############################################

def pop3_dele(s, rank, verbose):
    """
    Sends the DELE command to the POP3 server to delete a message.

    Parameters:
        - s (socket): The socket connected to the POP3 server.
        - rank (int): The rank of the message to delete.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    try:
        s.sendall(f"DELE {rank}\r\n".encode("utf-8"))
        ans=s.recv(MAXLINE).decode("utf-8")
        display_response(ans,verbose)
        
        if ans.startswith("+OK"):
            if(verbose==True):
                print("DELE success!")
            ok=True
        else:
            if(verbose==True):
                print("DELE failed!")
        return ok, ans
    except Exception as e:
        print(f"Error DELE: {e}")

###############################################

def pop3_quit(s, verbose):
    """
    Sends the QUIT command to the POP3 server to terminate the connection.

    Parameters:
        - s (socket): The socket connected to the POP3 server.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    try:
        s.sendall("QUIT\r\n".encode("utf-8"))
        ans=s.recv(MAXLINE).decode("utf-8")
        
        if ans.strip().startswith("+OK"):
            if(verbose==True):
                print("QUIT success!")
            ok=True
        else:
            if(verbose==True):
                print("QUIT failed!")
        return ok, ans
    except Exception as e:
        print(f"Error QUIT: {e}")

### EOF
