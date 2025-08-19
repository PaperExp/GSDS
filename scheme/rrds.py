import hashlib
import random
from .base_scheme import BaseScheme

class rrds(BaseScheme):
    def __init__(self) -> None:
        # global arguments
        self.chunk_len = 128
        self.index_idc = {}

    def __search_chunks(self, idxs):
        exist_mark = []
        for idx in idxs:
            if idx in self.index_idc.keys():
                exist_mark.append(True)
            else:
                exist_mark.append(False)
        return exist_mark
    
    def __get_response(self, m : int, N : int) -> int:
        """
        :param m: the number of chunks that missing in the index
        :param N: the total number of chunks in the upload request
        """
        if m == 0:
            return 1
        elif m == N - 1:
            return N
        return m
    
    def upload(self, idxs):
        exist_mark = self.__search_chunks(idxs)
        for idx in idxs:
            self.index_idc[idx] = 1
        
        m = 0
        for is_chunk_exist in exist_mark:
            # count the number of chunks that are missing in the index
            m += 1 if not is_chunk_exist else 0
        return self.__get_response(m, len(idxs))
    
    def get_response_chunks_num(self, response) -> int:
        return response