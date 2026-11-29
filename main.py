import socket, struct, time, zlib, random, os
from dotenv import load_dotenv

load_dotenv()

IP_MDM_RECEIVER = os.getenv("IP_MDM_RECEIVER")
PORT_MDM_RECEIVER = int(os.getenv("PORT_MDM_RECEIVER"))
METER_ID = int(os.getenv("METER_ID"))
TIME_TO_SLEEP = float(os.getenv("TIME_TO_SLEEP"))

# cria o socket UDP, AF_INET = IPv4, SOCK_DGRAM = UDP
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# dados do pacote
kwh = 0
sequence_number = 1

while True:
  # variação do consumo
  kwh += random.uniform(0.00001, 0.00007) * TIME_TO_SLEEP
  timestamp = time.time()

  # monta o corpo do pacote
  # ">": big-endian, ordem de bytes de rede, o mesmo que o Java usa por padrão
  # "I": inteiro sem sinal de 4 bytes (METER_ID e sequence_number)
  # "d": double de 8 bytes (timestamp em segundos e kwh)
  # total: 24 bytes
  # vídeo sobre endianness: https://www.youtube.com/watch?v=LxvFb63OOs8
  body = struct.pack(">IIdd", METER_ID, sequence_number, timestamp, kwh)

  # adiciona o calculo do CRC-32 (Cyclical Redundancy Check c/ 32 Bits) no final do pacote
  # total: 28 bytes
  # vídeo sobre o CRC-32: https://www.youtube.com/watch?v=niN94QR5v0Y
  crc = zlib.crc32(body)
  packet = body + struct.pack(">I", crc)

  rand = random.randint(0, 9999)

  # simular CRC inválido/perda de pacote
  if rand == 247:
    bodyFake = struct.pack(">IIdd", METER_ID - 1, sequence_number + 1, time.time() -3, kwh +2)
    packet = body + struct.pack(">I", zlib.crc32(bodyFake))

  # simular pacotes fora de ordem
  # elif rand == 247 +1:
  #   body = struct.pack(">IIdd", METER_ID, sequence_number - random.randint(1, 10), time.time(), kwh)
  #   packet = body + struct.pack(">I", zlib.crc32(body))

  # # simular pacote repetido
  # elif rand == 247 +2:
  #   sequence_number -= 1
  #   body = struct.pack(">IIdd", METER_ID, sequence_number, time.time(), kwh)
  #   packet = body + struct.pack(">I", zlib.crc32(body))

  # # simular pacotes perdidos
  # elif rand == 247 +2:
  #   sequence_number += random.randint(1, 10)
  #   body = struct.pack(">IIdd", METER_ID, sequence_number, time.time(), kwh)
  #   packet = body + struct.pack(">I", zlib.crc32(body))
    
  # envia pacote no ip e porta
  sock.sendto(packet, (IP_MDM_RECEIVER, PORT_MDM_RECEIVER))
  sequence_number += 1

  # Exibe informações adicionais do pacote
  print(f"id = {METER_ID} | seq = {sequence_number} | ts = {int(timestamp * 1000)} | kwh = {kwh:.5f} | crc = {crc}")
  time.sleep(TIME_TO_SLEEP)
