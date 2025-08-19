import os
import random

base_f = b''

def generate_file(base_directory : str, block_len : int, rate : float):
    global base_f
    if len(base_f) < 100 * block_len:
        base_f = read_files_until_byte_limit(base_directory, block_len * 100)
    base_num = int(100 * rate)
    return append_bytes(base_f[0 : base_num * block_len], 100 - base_num, block_len)

def read_files_until_byte_limit(directory: str, byte_limit: int) -> bytes:
    bytes_read = 0
    file_contents = b""
    for filepath in get_all_files(directory):
        with open(filepath, "rb") as f:
            file_bytes = f.read()
            if bytes_read + len(file_bytes) > byte_limit:
                file_bytes = file_bytes[:byte_limit - bytes_read]
            file_contents += file_bytes
            bytes_read += len(file_bytes)
            if bytes_read >= byte_limit:
                break
    return file_contents

def get_all_files(path):
    files = []
    for dirpath, dirnames, filenames in os.walk(path):
        for filename in filenames:
            files.append(os.path.join(dirpath, filename))
    return files

def readDir(path : str, fcnt : int, minSize : int = 0, maxSize : int = 1 << 26):
    file_paths = []
    cnt = 0
    for root, dirs, files in os.walk(path):
        for file in files:
            fpath = os.path.join(root, file)
            if os.path.getsize(fpath) >= minSize and os.path.getsize(fpath) <= maxSize:
                file_paths.append(fpath)
                cnt += 1
            if cnt >= fcnt:
                break
        if cnt >= fcnt:
            break
    return file_paths, cnt

def append_bytes(existing_bytes: bytes, block_num : int, block_len : int):
    new_bytes = existing_bytes
    for i in range(block_num):
        new_bytes += generate_random_bytes(block_len)
    return new_bytes

def generate_random_bytes(size: int) -> bytes:
    return bytes([random.randint(0, 255) for _ in range(size)])

def replace_random_bytes(fb : bytes, rd_rate : float):
    if rd_rate > 1 or rd_rate < 0:
        raise Exception("rd_rate should be in [0, 1]")
    fb_len = len(fb)
    rd_num = int(fb_len * rd_rate)
    # replace end of bytes with random bytes
    return fb[0 : fb_len - rd_num] + generate_random_bytes(rd_num)