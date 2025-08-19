import hashlib

def dvd_blocks(f : bytes, chunk_len : int):
    chunks = []
    for i in range(0, len(f), chunk_len):
        chunks.append(f[i : min(len(f), i + chunk_len)])
    return chunks

def compute_idx(chunk : bytes):
    hash_func = hashlib.md5(chunk)
    return hash_func.hexdigest()

def compute_idxs(chunks : list):
    idxs = []
    for chunk in chunks:
        idxs.append(compute_idx(chunk))
    return idxs