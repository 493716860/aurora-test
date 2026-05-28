"""日志工具：为框架提供统一 logger，输出到控制台和本地 logs 目录。"""

import os
import logging
from datetime import datetime

# 创建logs目录
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

logger = logging.getLogger("QA_Automation")
logger.setLevel(logging.INFO)

# 避免重复添加Handler
if not logger.handlers:
    # 格式化器
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s')

    # 文件日志
    log_file = os.path.join(log_dir, f"auto_{datetime.now().strftime('%Y%m%d')}.log")
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)

    # 控制台日志
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
