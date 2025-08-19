import random
import math
from .base_scheme import BaseScheme

class gsds(BaseScheme):
    def __init__(self) -> None:
        # global arguments
        self.chunk_len = 128
        self.index_idc = {}

    def __search_chunks(self, idxs):
        exist_mark = []
        for idx in idxs:
            if idx in self.index_idc.keys():
                exist_mark.append(1)
            else:
                exist_mark.append(0)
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
    
    def reshuffle_idxs(self, idxs, exist_mark):
        """
        :param idxs: the list of chunk indexes
        :param exist_mark: the list of boolean values indicating whether each chunk exists in the index
        """
        new_idxs = []
        new_exist_mark = []
        new_order = random.sample(range(len(idxs)), len(idxs))
        for i in range(len(new_order)):
            new_idxs.append(idxs[new_order[i]])
            new_exist_mark.append(exist_mark[new_order[i]])     
        return new_idxs, new_exist_mark
    
    def get_group(self, exist_mark, new_exist_mark):
        """
        :param exist_mark: the list of boolean values indicating whether each chunk exists in the index
        :param new_exist_mark: the list of boolean values indicating whether each chunk exists in the index after reshuffling
        """
        group = []
        current_length = 0
        x = math.ceil(math.log2(len(exist_mark) - 1))
        for i in range(len(exist_mark) // x):
            d_i = 0
            base_i = i * x
            for j in range(x):
                d_i <<= 1
                d_i |= (exist_mark[base_i + j] ^ new_exist_mark[base_i + j]) & 0b1
            if current_length + d_i > len(exist_mark):
                d_i = len(exist_mark) - current_length
                group.append(d_i)
                return x, group
            group.append(d_i)
            current_length += d_i
        if len(exist_mark) % x != 0:
            d_i = 0
            for j in range(len(exist_mark) % x):
                d_i <<= 1
                d_i |= (exist_mark[-j - 1] ^ new_exist_mark[-j - 1]) & 0b1
            if current_length + d_i > len(exist_mark):
                d_i = len(exist_mark) - current_length
            group.append(d_i)
            current_length += d_i
        if current_length < len(exist_mark):
            d_i = len(exist_mark) - current_length
            group.append(d_i)
        return x, group
    
    def upload(self, idxs):
        exist_mark = self.__search_chunks(idxs)
        for idx in idxs:
            self.index_idc[idx] = 1
        
        new_idxs, new_exist_mark = self.reshuffle_idxs(idxs, exist_mark)
        x, group = self.get_group(exist_mark, new_exist_mark)
        current_idx = 0
        response = 0
        for d in group:
            if d != 0:
                group_exist_num = sum(new_exist_mark[current_idx:current_idx + d])
                response += self.__get_response(d - group_exist_num, d)
                current_idx += d
        return response
    
    def get_response_chunks_num(self, response) -> int:
        return response