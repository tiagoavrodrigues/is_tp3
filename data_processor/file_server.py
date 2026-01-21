import socket

HOST = "0.0.0.0"
PORT = 50051
FILE = "products_processed.csv"

def serve(host=HOST, port=PORT, file_path=FILE):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(1)

    print("Server listening on", host, ":", port)

    while True:
        connection, address = server.accept()
        print("Connection from:", address)

        with connection, open(file_path, "rb") as file:
            while True:
                chunk = file.read(1024)
                if not chunk:
                    break
                connection.sendall(chunk)

        print("File sent, ready for next client")

serve()
