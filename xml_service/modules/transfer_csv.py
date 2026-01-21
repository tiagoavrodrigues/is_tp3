import socket

HOST = 'data_processor'
PORT = 50051
FILE = 'produtos.csv'

def transfer_processed_csv(host=HOST, port=PORT, file_path=FILE):

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((host, port))
        print('Connected to', host)

        with  open(file_path, 'wb') as file:
            while True:
                data = client.recv(1024)  # Receive 1024 bytes
                if not data:
                    break
                file.write(data)

        print("File saved as", file_path)
