# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The linear programmes of the wedges, all solved in one thread that never ends (spec 005, decision 28).

HiGHS, the solver of ``scipy.optimize.linprog``, keeps a group of threads of its own for each thread that calls it.
When the calling thread ends, it tells them to stop and lets them go without waiting for them. On Windows that ended
at times in an access violation (0xC0000005), which closes the process, or in the next call never returning. The MCP
server runs each long calculation in a thread that ends, so it stopped answering.

With one calling thread that lasts as long as the process, that group is made once and never let go. The programmes
take turns, which costs nothing here: each takes about a millisecond. No other module calls the solver of SciPy.
"""

from __future__ import annotations

import queue
import threading
from concurrent.futures import Future
from typing import Any

from scipy import optimize

THREAD_NAME = "ogr-infrablock-linear"

_lock = threading.Lock()
_asked: queue.SimpleQueue = queue.SimpleQueue()
_thread: threading.Thread | None = None


def _serve() -> None:
    while True:
        answer, args, kwargs = _asked.get()
        try:
            answer.set_result(optimize.linprog(*args, **kwargs))
        except BaseException as error:  # noqa: BLE001  (it goes to whoever asked; this thread must not end)
            answer.set_exception(error)
        del answer, args, kwargs  # nothing of a programme is kept while waiting for the next


def linprog(*args: Any, **kwargs: Any) -> optimize.OptimizeResult:
    """``scipy.optimize.linprog`` with the same arguments, result and errors, from any thread."""

    global _thread
    with _lock:
        if _thread is None:
            # a daemon: the end of the program does not wait for it
            _thread = threading.Thread(target=_serve, name=THREAD_NAME, daemon=True)
            _thread.start()
    answer: Future = Future()
    _asked.put((answer, args, kwargs))
    return answer.result()
