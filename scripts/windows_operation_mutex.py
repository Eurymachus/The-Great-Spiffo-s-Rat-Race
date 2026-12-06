"""Use the same kernel mutex namespace as the Windows deployment launchers."""
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import hashlib
import os


HOST_MUTEXES = {
    "staging": r"Global\RatRaceStagingBackup",
    "live": r"Global\RatRaceLiveMaintenance",
}


class OperationBusy(RuntimeError):
    pass


def isolated_mutex_name(root):
    identity = hashlib.sha256(os.path.normcase(str(root)).encode()).hexdigest()[:32]
    return "Local\\RatRaceIsolatedBackup-" + identity


@contextmanager
def operation_mutex(name):
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.CreateMutexW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
    api.CreateMutexW.restype = wintypes.HANDLE
    api.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    api.WaitForSingleObject.restype = wintypes.DWORD
    api.ReleaseMutex.argtypes = (wintypes.HANDLE,)
    api.ReleaseMutex.restype = wintypes.BOOL
    api.CloseHandle.argtypes = (wintypes.HANDLE,)
    api.CloseHandle.restype = wintypes.BOOL
    handle = api.CreateMutexW(None, False, name)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        result = api.WaitForSingleObject(handle, 0)
        if result == 258:
            raise OperationBusy("A deployment, backup or recovery operation is active.")
        if result not in (0, 128):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            yield
        finally:
            if not api.ReleaseMutex(handle):
                raise ctypes.WinError(ctypes.get_last_error())
    finally:
        api.CloseHandle(handle)
