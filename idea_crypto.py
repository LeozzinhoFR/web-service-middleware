# idea_crypto.py
import binascii

# --- SUA LÓGICA ORIGINAL (INÍCIO) ---
MODULO = 0x10000
MODULO_MUL = 0x10001


def mul(x, y):
    if x == 0: x = MODULO_MUL - 1
    if y == 0: y = MODULO_MUL - 1
    r = (x * y) % MODULO_MUL
    if r == MODULO_MUL - 1: r = 0
    return r


def add(x, y):
    return (x + y) % MODULO


def generate_subkeys(key_128):
    if len(key_128) != 16: raise ValueError("Chave deve ter 16 bytes")
    subkeys = []
    key_int = int.from_bytes(key_128, byteorder='big')
    for _ in range(52):
        k = (key_int >> (128 - 16)) & 0xFFFF
        subkeys.append(k)
        key_int = ((key_int << 25) | (key_int >> (128 - 25))) & ((1 << 128) - 1)
    return subkeys


def idea_encrypt_block(block, subkeys):
    # Sua função exata de encriptação de bloco de 64 bits
    x1, x2, x3, x4 = [int.from_bytes(block[i:i + 2], "big") for i in range(0, 8, 2)]
    idx = 0
    for _ in range(8):
        k1, k2, k3, k4, k5, k6 = subkeys[idx:idx + 6]
        idx += 6
        y1, y2, y3, y4 = mul(x1, k1), add(x2, k2), add(x3, k3), mul(x4, k4)
        t0 = mul(y1 ^ y3, k5)
        t1 = mul((t0 + (y2 ^ y4)) % MODULO, k6)
        t2 = (t0 + t1) % MODULO
        x1, x2, x3, x4 = y1 ^ t1, y2 ^ t2, y3 ^ t1, y4 ^ t2

    k1, k2, k3, k4 = subkeys[48:52]
    return (mul(x1, k1).to_bytes(2, "big") + add(x2, k2).to_bytes(2, "big") +
            add(x3, k3).to_bytes(2, "big") + mul(x4, k4).to_bytes(2, "big"))


# --- SUA LÓGICA ORIGINAL (FIM) ---

# --- ADAPTAÇÃO PARA STRINGS E MODO CTR ---

def crypt_ctr_mode(text_bytes, key_bytes):
    """
    Usa o modo Counter (CTR) para encriptar/desencriptar strings de qualquer tamanho
    usando apenas a função de encriptação do IDEA.
    """
    subkeys = generate_subkeys(key_bytes)
    output = bytearray()

    # Nonce fixo para o exercício (em produção seria aleatório)
    nonce = 0x1234567890ABCDEF

    # Processa byte a byte
    for i, byte in enumerate(text_bytes):
        # Cria um bloco contador baseado no índice
        counter_block = (nonce + (i // 8)).to_bytes(8, 'big')

        # Encripta o contador usando SUA função IDEA
        keystream_block = idea_encrypt_block(counter_block, subkeys)

        # Faz o XOR do texto com o fluxo de chave (Keystream)
        keystream_byte = keystream_block[i % 8]
        output.append(byte ^ keystream_byte)

    return output


def encrypt_string(plaintext, key_str="1234567890ABCDEF"):
    key = key_str.encode('utf-8')
    data = plaintext.encode('utf-8')
    encrypted = crypt_ctr_mode(data, key)
    return encrypted.hex()


def decrypt_string(ciphertext_hex, key_str="1234567890ABCDEF"):
    key = key_str.encode('utf-8')
    data = bytes.fromhex(ciphertext_hex)
    # No modo CTR, a operação de desencriptar é igual à de encriptar
    decrypted = crypt_ctr_mode(data, key)
    return decrypted.decode('utf-8')