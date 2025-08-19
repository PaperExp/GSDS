import hashlib
import random
from scheme import ps, gsds

def test_ps():
    scheme = ps()
    exist_list = {}
    for i in range(11):
        exist_list[hashlib.md5(str(i).encode("utf-8")).hexdigest()] = True if random.randint(0, 9) > 4 else False
    group = scheme.find_match(exist_list)
    for item in group:
        print("item: ", item.idx1, item.idx2, item.idx3, str(item.exist_mark))
    print(scheme.compute_response(group))

def test_gsds():
    scheme = gsds()
    idxs = []
    for i in range(11):
        idxs.append(hashlib.md5(str(i).encode("utf-8")).hexdigest())
    exist_mark = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0]
    new_idxs, new_exist_mark = scheme.reshuffle_idxs(idxs, exist_mark)
    print('new_idxs: ', new_idxs)
    print('new_exist_mark: ', new_exist_mark)
    group = scheme.get_group(exist_mark, new_exist_mark)
    print('group: ', group)
    response = scheme.upload(idxs)
    print('response: ', response)
        
if __name__ == '__main__':
    test_gsds()