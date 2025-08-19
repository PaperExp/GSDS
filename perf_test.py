import os

from lib import readDir, dvd_blocks, compute_idxs
from scheme import BaseScheme, zeus, rrds, cider, tcc_2024, gsds, ps

rst_path = './result/perf/' # 实验结果存放路径
db_path = ('../db/maildir/', '../db/linux-log/var/log/')    # 数据集路径
db_size = (25 << 10, 1 << 13)   # 设置数据集中读取文件的最小大小
chunk_size = 1 << 7  # 128 B
loop = 2000 # 读取数据集文件的最大数量

def __init_serv(serv : BaseScheme, idxs):
    for idx in idxs:
        serv.index_idc[idx] = 1

def test_comm_duplicate(fps : list, schemes : list, duplicate_rate : float):
    """
    :param fps: 文件路径列表
    :param schemes: 待测试的方案列表
    :param duplicate_rate: 重复率
    :return:
    """
    result = [0] * len(schemes) # store the performance result for each scheme
    for fp in fps:
        with open(fp, 'rb') as f:
            content = f.read()
        chunks = dvd_blocks(content, chunk_size)
        idxs = compute_idxs(chunks)
        init_cnt = int(len(idxs) * duplicate_rate)
        for i, serv in enumerate(schemes):
            __init_serv(serv, idxs[:init_cnt])
            response = serv.upload(idxs)
            result[i] += serv.get_response_chunks_num(response) * chunk_size
    return result

def test_comm(db : int = 0):
    fps = readDir(db_path[db], loop, db_size[db], 35 << 10)
    print(str(fps[1]))  # 实际读取到的数据集中文件数量
    schemes = [zeus(), rrds(), cider(), tcc_2024(), gsds(), ps()] # add all schemes you want to test here
    with open(os.path.join(rst_path, f'comm_{db}.csv'), 'w') as f:
        f.write('scheme, ')
        for i, serv in enumerate(schemes):
            f.write(f'{serv.__class__.__name__}, ')
        f.write('\n')
    for duplicate_rate in range(1, 11):
        result = test_comm_duplicate(fps[0], schemes, duplicate_rate * 0.1)
        with open(os.path.join(rst_path, f'comm_{db}.csv'), 'a') as f:
            f.write(f'{duplicate_rate * 0.1}, ')
            for i, serv in enumerate(schemes):
                f.write(f'{result[i]}, ')
            f.write('\n')
    
def _main():
    if not os.path.exists(rst_path):
        os.makedirs(rst_path)
    print('start performance test...')
    print('testing on the Enron Email dataset...')
    test_comm(0) # test on the Enron Email dataset
    print('testing on the Linux Log dataset...')
    test_comm(1) # test on the linux log dataset
    print('performance test done!')

if __name__ == '__main__':
    _main()
