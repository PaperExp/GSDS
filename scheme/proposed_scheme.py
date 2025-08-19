from .base_scheme import BaseScheme

class matched_group:
    def __init__(self, idx1, idx2, idx3, exist_mark):
        self.idx1 = idx1
        self.idx2 = idx2
        self.idx3 = idx3
        self.exist_mark = exist_mark

class ps(BaseScheme):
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
        if m == 0 or m == 1 or m == 2:
            return 2
        elif m == N or m == N - 1 or m == N - 2:
            return N
        return m
    
    def __compute_short_idx(self, idx, short_len : int):
        return idx[:short_len] if len(idx) >= short_len else idx
    
    def find_match(self, exist_list : dict) -> list:
        """
        :param exist_list: the dictionary object of index hash with exist mark
        :return: the match result with 3 index in each group
        """
        group = []
        for short_len in range(10, 0, -1):
            temp_group = {}
            for idx in exist_list.keys():
                # compute the short index
                short_idx = self.__compute_short_idx(idx, short_len)
                if short_idx not in temp_group:
                    temp_group[short_idx] = []
                temp_group[short_idx].append(idx)
            # now check for matched groups
            for short_idx, idx_list in temp_group.items():
                while len(idx_list) >= 3:
                    # add item from temp to group
                    exist_mark = exist_list[idx_list[0]] and exist_list[idx_list[1]] and exist_list[idx_list[2]]
                    group.append(matched_group(idx_list[0], idx_list[1], idx_list[2], exist_mark))
                    # delete idx in dict
                    for j in range(3):
                        del exist_list[idx_list[j]]
                    # delete idx in tem group
                    del idx_list[:3]
            if len(exist_list) == 0:
                break
        # add remainder idx to group 
        while len(exist_list) >= 3:
            group_keys = list(exist_list.keys())[:3]
            exist_mark = exist_list[group_keys[0]] and exist_list[group_keys[1]] and exist_list[group_keys[2]]
            group.append(matched_group(group_keys[0], group_keys[1], group_keys[2], exist_mark))
            for group_key in group_keys:
                del exist_list[group_key]
        # handle the last items that cannot match 3
        if len(exist_list) == 2:
            group_keys = list(exist_list.keys())
            exist_mark = exist_list[group_keys[0]] and exist_list[group_keys[1]]
            group.append(matched_group(group_keys[0], group_keys[1], "00", exist_mark))
        elif len(exist_list) == 1:
            group_keys = list(exist_list.keys())
            group.append(matched_group(group_keys[0], "00", "00", exist_list[group_keys[0]]))
        return group
    
    def compute_response(self, groups: list) -> int:
        m = 0
        for item in groups:
            m += 0 if item.exist_mark else 1
        return m
    
    def upload(self, idxs):
        """
        :param idxs: the index list
        :return: match rule of groups, the number of groups that need to upload
        """
        exist_mark = self.__search_chunks(idxs)
        exist_list = {}
        for i, idx in enumerate(idxs):
            exist_list[idx] = exist_mark[i]
        for idx in idxs:
            self.index_idc[idx] = 1
        
        group = self.find_match(exist_list)
        return group, self.__get_response(self.compute_response(group), len(group))
    
    def get_response_chunks_num(self, response) -> int:
        return response[1] * 3 # each group has 3 items
