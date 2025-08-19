import random
from .base_scheme import BaseScheme

class cider(BaseScheme):
    def __init__(self) -> None:
        # global arguments
        self.chunk_len = 128
        self.K = 10000
        self.index_idc = {}

    def __search_chunks(self, idxs):
        exist_mark = []
        for idx in idxs:
            if idx in self.index_idc.keys():
                exist_mark.append(True)
            else:
                exist_mark.append(False)
        return exist_mark
    
    def __get_exist_chunks_num(self, exist_mark):
        return sum(exist_mark)
    
    def upload(self, idxs):
        # if (len(idxs) > self.K):
        #     raise ValueError("The number of chunks is greater than K.")
        exist_mark = self.__search_chunks(idxs)
        for idx in idxs:
            self.index_idc[idx] = 1
        
        upload_chunks_num = len(exist_mark) - self.__get_exist_chunks_num(exist_mark)
        if upload_chunks_num == len(idxs):
            return upload_chunks_num
        else:
            return upload_chunks_num + random.randint(0, 1)
        
    def get_response_chunks_num(self, response) -> int:
        return response