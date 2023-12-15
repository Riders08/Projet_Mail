#!/usr/bin/python3

# Module: sendlib.py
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
TIMEOUT = 10
MAXLINE= 1024

###############################################
###               SMTP/CLIENT               ###
###############################################

def smtp_connect(host, port, secure, verbose):
    """
    Connects the socket to the specified SMTP server.

    Parameters:
        - host (str): The address of the SMTP server.
        - port (int): The port of the SMTP server.
        - secure (bool): Indicates whether the connection should be secure.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - s (socket): The socket connected to the SMTP server.
    """
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
    s.connect((host,port))

    if secure==True:
        context = ssl.create_default_context()
        s= context.wrap_socket(s, server_hostname=host)


    if verbose==True:
        debug= s.recv(MAXLINE).decode()
        print(debug)

    return s

###############################################

def smtp_hello(s, verbose):
    """
    Sends the EHLO command to the SMTP server.

    Parameters:
        - s (socket): The socket connected to the SMTP server.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    s.sendall(f"EHLO  {DOMAIN}\r\n".encode("utf-8"))
    ans=(s.recv(MAXLINE).decode("utf-8")).split("\n")
    if (verbose):
        print(f"Reception: {ans}")
    
    if (ans[0].startswith("220")):
        ans.pop(0)
    ans=''.join(ans)
    
    if ans.startswith("250"):
        ok=True
        if(verbose):
            print("EHLO success")
    else:
        if (verbose):
            res=(f"error debug {ans} ")
            print(res)

    return ok, ans


###############################################

def smtp_auth(s, login, password, verbose):
    """
    Authenticates the client with the SMTP server using AUTH PLAIN method.

    Parameters:
        - s (socket): The socket connected to the SMTP server.
        - login (str): The username for authentication.
        - password (str): The password for authentication.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if authentication is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    data = f"{login}\x00{password}"

    s.sendall(f"AUTH PLAIN {data}\r\n".encode("utf-8"))
    ans = s.recv(MAXLINE).decode("utf-8")
    if (verbose):
        print(f"Reception: {ans}")

    if not ans.startswith("235"):
        if verbose:
            print(f"Authentication error: {ans}")
    else:
        ok = True
        if verbose:
            print("Authentication success.")
    return ok, ans

###############################################

def smtp_noop(s, verbose):
    """
    Sends the NOOP command to the SMTP server.

    Parameters:
        - s (socket): The socket connected to the SMTP server.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    s.sendall(f"NOOP\r\n".encode("utf-8"))
    
    ans=(s.recv(MAXLINE).decode("utf-8"))
    if (verbose):
        print(f"Reception: {ans}")

    if ans.startswith("250"):
        ok=True
        if(verbose):
            print("NOOP success!")
    else:
        if (verbose):
            print("NOOP failed!")

    return ok, ans

###############################################

def smtp_send(s, msg, verbose):
    """
    Sends the specified message to the SMTP server.

    Parameters:
        - s (socket): The socket connected to the SMTP server.
        - msg (email.message.EmailMessage): The message to send.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the send is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    message = (
        f"From: {msg['From']}\r\n"
        f"To: {msg['To']}\r\n"
        f"Subject: {msg['Subject']}\r\n"
        f"Date: {msg['Date']}\r\n\r\n"
        f"{msg.get_payload()}\r\n"
    )
    
    s.sendall(message.encode("utf-8"))
    ans = s.recv(MAXLINE).decode("utf-8").split("\n")
    if ans[0].startswith("220"):
        ans.pop(0)
    ans = ''.join(ans)

    if ans.startswith("250"):
        ok = True

    if verbose:
        print(f"Server response: {ans}")
        
    return ok, ans

###############################################


def smtp_quit(s, verbose):
    """
    Sends the QUIT command to the SMTP server to terminate the connection.

    Parameters:
        - s (socket): The socket connected to the SMTP server.
        - verbose (bool): Indicates whether debug messages should be displayed.

    Returns:
        - ok (bool): Server status (True if the command is successful, False otherwise).
        - ans (str): Server response.
    """
    ok = False
    ans = ""
    s.sendall(f"QUIT\r\n".encode("utf-8"))
    
    ans = s.recv(MAXLINE).decode("utf-8").split("\n")
    if ans[0].startswith("220"):
        ans.pop(0)
    ans = ''.join(ans)
    
    if ans.startswith("250"):
        ok = True
    
    if verbose:
        res=(f"error: {ans} ")
        print(res)

    return ok, ans

### EOF
