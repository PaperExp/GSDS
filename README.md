# 实验设计代码

## 数据集
> Enron Email  
> Linux Logs  

## 文件结构
> lib/  ->  一些基础读写操作的库  
> result/  ->  实验结果
> scheme/  ->  方案实现  
> perf_test.py  ->  性能实验  
> secu_test.py  ->  安全性实验  

*注：module_test.py、from_remote.sh、to_remote.sh是debug和跑实验用的，不用管。*

## 实验设计
### 性能实验
对比方案：ZEUS、RRDS、CIDER、GSDS、TCC_2024(Enhanced ZEUS)、本方案
### 安全性实验
对比方案：本方案、GSDS、TCC_2024(Enhanced ZEUS)
