import os
import random

from lib import readDir, generate_random_bytes, dvd_blocks, compute_idx, compute_idxs
from scheme import BaseScheme, tcc_2024, ps, gsds

rst_path = './result/secu/'
db_path = ('../db/maildir/', '../db/linux-log/var/log/')
chunk_size = 1 << 7  # 128 B
loop = 1000

def __init_serv(serv : BaseScheme, idxs):
    for idx in idxs:
        serv.index_idc[idx] = 1

def __check_tcc_exposure(target_chunk_pos : list, public_chunk_pos : list) -> bool:
    """
    :param target_chunk_pos: 目标块的位置
    :param public_chunk_pos: 公共块的位置
    :return: 是否暴露
    """
    exposure_cnt = 0
    no_random_chunk_pos = target_chunk_pos + public_chunk_pos
    for tpos in target_chunk_pos:
        group_base_pos = (tpos // 3) * 3  # 计算所在组的基准位置，假设每组3个块
        # 仅当组合为1目标块+1公开块+1随机块才暴露
        if tpos == group_base_pos:
            # 检查2、3两个块是否为公开块和随机块
            if (group_base_pos + 1 in public_chunk_pos) and (group_base_pos + 2 not in no_random_chunk_pos) or \
                (group_base_pos + 2 in public_chunk_pos) and (group_base_pos + 1 not in no_random_chunk_pos):
                # 1目标块+1公开块+1随机块
                exposure_cnt += 1
        if tpos == group_base_pos + 1:
            # 检查1、3两个块是否为公开块和随机块
            if (group_base_pos in public_chunk_pos) and (group_base_pos + 2 not in no_random_chunk_pos) or \
                (group_base_pos + 2 in public_chunk_pos) and (group_base_pos not in no_random_chunk_pos):
                # 1目标块+1公开块+1随机块
                exposure_cnt += 1
        if tpos == group_base_pos + 2:
            # 检查1、2两个块是否为公开块和随机块
            if (group_base_pos in public_chunk_pos) and (group_base_pos + 1 not in no_random_chunk_pos) or \
                (group_base_pos + 1 in public_chunk_pos) and (group_base_pos not in no_random_chunk_pos):
                # 1目标块+1公开块+1随机块
                exposure_cnt += 1
    return exposure_cnt

def test(target_chunk_cnt=1):
    fps = readDir(db_path[0], 100, 13 << 10)
    public_chunk_rates = [0.1, 0.5, 0.9]   # 公共块比例
    test_chunk_cnt = 100    # 用于攻击的总块数
    # 预备输出文件
    with open(rst_path + 'result' + str(target_chunk_cnt) + '.csv', 'w') as f:
        f.write('public_chunk_rate, ps, gsds, tcc_2024\n')
    for public_chunk_rate in public_chunk_rates:
        expose_num = [0, 0, 0] # 暴露次数
        # 计算公开块数量和随机块数量，目标块数量为1
        public_chunk_num = int(test_chunk_cnt * public_chunk_rate)
        random_chunk_num = test_chunk_cnt - public_chunk_num - target_chunk_cnt
        for i in range(loop):
            schemes = [ps(), gsds(), tcc_2024()]
            for fp in fps[0]:
                with open(fp, 'rb') as f:
                    content = f.read()
                chunks = dvd_blocks(content, chunk_size)
                chunks = chunks[:test_chunk_cnt] # 只测试前test_chunk_cnt个块
                reshuffle_idxs = random.sample(range(len(chunks)), len(chunks))
                target_chunk_pos = reshuffle_idxs[:target_chunk_cnt]
                public_chunk_pos = reshuffle_idxs[target_chunk_cnt:target_chunk_cnt + public_chunk_num]
                random_chunk_idxs = reshuffle_idxs[target_chunk_cnt + public_chunk_num:]
                idxs = compute_idxs(chunks)
                for i, serv in enumerate(schemes):
                    if i == 2:
                        expose_num[i] += __check_tcc_exposure(target_chunk_pos, public_chunk_pos)
                        continue
                    __init_serv(serv, idxs)
                    # 替换 random chunk
                    for ridx in random_chunk_idxs:
                        idxs[ridx] = compute_idx(generate_random_bytes(chunk_size))
                    # 剩余为 target chunks + public chunks
                    serv_rst = serv.upload(idxs)
                    # 检查是否触发下边界
                    if serv_rst == random_chunk_num:
                        expose_num[i] += target_chunk_cnt
        with open(rst_path + 'result' + str(target_chunk_cnt) + '.csv', 'a') as f:
            f.write(str(public_chunk_rate) + ', ')
            for expose in expose_num:
                f.write(str(expose / (loop * fps[1] * target_chunk_cnt) * 100) + '%, ')                  
            f.write('\n')

if __name__ == '__main__':
    if not os.path.exists(rst_path):
        os.makedirs(rst_path)
    for i in range(1, 5):
        test(i)
    # target_chunk_pos = [0, 5, 7]
    # public_chunk_pos = [1, 3, 4]
    # # 测试暴露
    # print(__check_tcc_exposure(target_chunk_pos, public_chunk_pos))