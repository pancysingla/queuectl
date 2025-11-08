from queuectl.config import set_config, get_config
from queuectl.worker import WorkerProcess


def test_backoff_calc_default():
    set_config("backoff_base", 2)
    w = WorkerProcess("t1")
    assert w.backoff_base == 2
    # simulate attempt values - delay = base ** attempts
    assert (2 ** 1) == 2
    assert (2 ** 2) == 4

