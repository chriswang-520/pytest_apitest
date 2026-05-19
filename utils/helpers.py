"""通用工具函数"""

import time


def poll_until(
    condition_fn, interval: float = 2.0, max_retries: int = 30, desc: str = ""
) -> bool:
    """轮询直到条件满足或超时"""
    for i in range(max_retries):
        if condition_fn():
            return True
        time.sleep(interval)
    return False
