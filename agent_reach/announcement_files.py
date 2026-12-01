"""Local-only, bounded file operations for announcement tickets."""

import os
import re
import stat
from contextlib import ExitStack, contextmanager
from pathlib import Path


def _ordinary(info, directory=False):
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValueError("linked_path")
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError("not_directory")
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("not_ordinary_file")


def _path(path):
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("absolute_local_path_required")
    if os.name == "nt":
        import ctypes

        if (
            not re.fullmatch("[a-zA-Z]:", path.drive)
            or ctypes.windll.kernel32.GetDriveTypeW(path.anchor) != 3
        ):
            raise ValueError("fixed_drive_required")
        if any(
            ":" in part or part.endswith((".", " ")) or Path(part).is_reserved()
            for part in path.parts[1:]
        ):
            raise ValueError("unsafe_path")
    return path


@contextmanager
def _windows_hold(path, directory):
    """Pin each named object without following reparse points or permitting replacement."""
    import ctypes
    from ctypes import wintypes

    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.CreateFileW.argtypes = (
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    )
    api.CreateFileW.restype = wintypes.HANDLE
    api.CloseHandle.argtypes = (wintypes.HANDLE,)
    # Read attributes; share READ only; OPEN_EXISTING; OPEN_REPARSE_POINT | BACKUP_SEMANTICS.
    handle = api.CreateFileW(str(path), 0x80, 1, None, 3, 0x02200000, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        _ordinary(path.lstat(), directory)
        yield path
    finally:
        api.CloseHandle(handle)


class Directories:
    """Hold the traversed parents until the caller has finished all handle-relative I/O."""

    def __init__(self, stack):
        self.stack = stack

    def child(self, parent, name, *, create=False, exclusive=False):
        if os.name == "nt":
            path = parent / name
            if create:
                path.mkdir(exist_ok=not exclusive)
            return self.stack.enter_context(_windows_hold(path, True))
        if create:
            try:
                os.mkdir(name, 0o700, dir_fd=parent)
            except FileExistsError:
                if exclusive:
                    raise
            # Persist the child name, including a directory just created by a competing writer.
            os.fsync(parent)
        descriptor = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        self.stack.callback(os.close, descriptor)
        return descriptor

    def open(self, path):
        path = _path(path)
        if os.name == "nt":
            parent = self.stack.enter_context(_windows_hold(Path(path.anchor), True))
        else:
            parent = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
            self.stack.callback(os.close, parent)
        for name in path.parts[1:]:
            parent = self.child(parent, name)
        return parent


def read_fixture(path, maximum):
    path = _path(path)
    if path.suffix.lower() != ".json":
        raise ValueError("fixture_extension")
    with ExitStack() as stack:
        parent = Directories(stack).open(path.parent)
        if os.name == "nt":
            stack.enter_context(_windows_hold(parent / path.name, False))
            stream = stack.enter_context(path.open("rb"))
        else:
            fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            stream = stack.enter_context(os.fdopen(fd, "rb"))
        info = os.fstat(stream.fileno())
        _ordinary(info)
        if info.st_size > maximum:
            raise ValueError("fixture_size")
        data = stream.read(maximum + 1)
        if len(data) > maximum:
            raise ValueError("fixture_size")
        return data


def publish(root, attempt, data, locators=None):
    """Allocate a private attempt exactly once and expose only a completed result."""
    if (
        len(data) > 8192
        or (locators is not None and len(locators) > 16384)
        or not re.fullmatch("[0-9a-f]{32}", attempt)
    ):
        raise ValueError("result_scope")
    with ExitStack() as stack:
        dirs = Directories(stack)
        root_dir = dirs.open(root)
        exchange = dirs.child(root_dir, ".myagentsearch", create=True)
        attempts = dirs.child(exchange, "attempts", create=True)
        owned = dirs.child(attempts, attempt, create=True, exclusive=True)
        if locators is not None:
            _write_new(owned, "locators.json", locators)
        # A reader requires a ticket for this final commit marker.
        _write_new(owned, "result.json", data)


def _write_new(owned, dest, data):
    stage = dest + ".tmp"
    if os.name == "nt":
        stream = (owned / stage).open("xb")
    else:
        fd = os.open(
            stage, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=owned
        )
        stream = os.fdopen(fd, "wb")
    # Only the caller that opened the stage exclusively can reach this cleanup.
    try:
        with stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == "nt":
            # Successful rename consumes the stage. An existing target is never replaced.
            os.rename(owned / stage, owned / dest)
        else:
            os.link(stage, dest, src_dir_fd=owned, dst_dir_fd=owned, follow_symlinks=False)
            os.fsync(owned)
    except OSError:
        if os.name == "nt":
            (owned / stage).unlink()
        raise
    finally:
        if os.name != "nt":
            os.unlink(stage, dir_fd=owned)
            os.fsync(owned)
