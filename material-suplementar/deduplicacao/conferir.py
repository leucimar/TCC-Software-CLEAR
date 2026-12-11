"""Referência SHA-512 e comparação com o CSV de grupos do CLEAR em Windows."""
import argparse
import csv
import ctypes
import hashlib
import json
import msvcrt
import os
import stat
from collections import defaultdict
from ctypes import wintypes
from pathlib import Path, PureWindowsPath

LONG_PREFIX = "\\\\?\\"

kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileW.argtypes = (
    wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE
)
kernel.CreateFileW.restype = wintypes.HANDLE
kernel.SetFileTime.argtypes = (wintypes.HANDLE, ctypes.c_void_p, ctypes.POINTER(wintypes.FILETIME), ctypes.c_void_p)
kernel.SetFileTime.restype = wintypes.BOOL
kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
kernel.CloseHandle.restype = wintypes.BOOL
BAD_HANDLE = ctypes.c_void_p(-1).value


def protected_open(path):
    handle = kernel.CreateFileW(LONG_PREFIX + str(path), 0x80000000 | 0x100, 7, None, 3, 0x08000000, None)
    if handle in (None, BAD_HANDLE):
        raise ctypes.WinError(ctypes.get_last_error())
    unchanged = wintypes.FILETIME(0xFFFFFFFF, 0xFFFFFFFF)
    if not kernel.SetFileTime(handle, None, ctypes.byref(unchanged), None):
        error = ctypes.WinError(ctypes.get_last_error())
        kernel.CloseHandle(handle)
        raise error
    try:
        descriptor = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except OSError:
        kernel.CloseHandle(handle)
        raise
    return os.fdopen(descriptor, "rb")

def relative(name):
    return PureWindowsPath(name).relative_to(ROOT).as_posix()

def inventory():
    files, dirs, issues = {}, set(), []
    walk_root = LONG_PREFIX + str(ROOT)
    for path, children, names in os.walk(walk_root, onerror=lambda error: issues.append(type(error).__name__)):
        for child in children[:]:
            target = os.path.join(path, child)
            info = os.lstat(target)
            if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                children.remove(child)
                issues.append("reparse_point")
            else:
                dirs.add(relative(target[len(LONG_PREFIX):]))
        for name in names:
            target = os.path.join(path, name)
            info = os.lstat(target)
            if not stat.S_ISREG(info.st_mode) or info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                issues.append("arquivo_especial")
                continue
            logical = relative(target[len(LONG_PREFIX):])
            files[logical] = (info.st_size, info.st_mtime_ns, info.st_atime_ns)
    return files, dirs, issues

def same_bytes(left, right):
    with protected_open(ROOT / left) as a, protected_open(ROOT / right) as b:
        while True:
            chunk = a.read(1024 * 1024)
            if chunk != b.read(1024 * 1024):
                return False
            if not chunk:
                return True

def dedup_reference(files):
    by_size = defaultdict(list)
    for path, (size, _, _) in files.items():
        by_size[size].append(path)
    result, skipped = [], {}
    hashed = 0
    for size, equal_length in by_size.items():
        if len(equal_length) < 2:
            continue
        hashes = defaultdict(list)
        for path in equal_length:
            try:
                with protected_open(ROOT / path) as fs:
                    hashes[hashlib.file_digest(fs, "sha512").digest()].append(path)
                hashed += 1
            except OSError as error:
                skipped[path] = getattr(error, "winerror", None) or error.errno
        for paths in hashes.values():
            buckets = []
            for path in paths:
                try:
                    group = next((group for group in buckets if same_bytes(group[0], path)), None)
                except OSError as error:
                    skipped[path] = getattr(error, "winerror", None) or error.errno
                    continue
                if group is None:
                    buckets.append([path])
                else:
                    group.append(path)
            result.extend(set(group) for group in buckets if len(group) > 1)
    return result, skipped, hashed


def main():
    global ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('acervo', type=Path)
    parser.add_argument('duplicatas_csv', type=Path)
    parser.add_argument('--separador', default=';')
    args = parser.parse_args()
    ROOT = args.acervo.resolve(strict=True)
    if not ROOT.is_dir() or str(ROOT).startswith('\\\\'):
        parser.error('Informe um diretório em volume local Windows.')
    files, _, issues = inventory()
    truth, skipped, hashed = dedup_reference(files)
    groups = defaultdict(set)
    with args.duplicatas_csv.open(encoding='utf-8-sig', newline='') as fp:
        for row in csv.DictReader(fp, delimiter=args.separador):
            raw = PureWindowsPath(row['Caminho'])
            key = relative(raw) if raw.is_absolute() else raw.as_posix()
            if key not in files:
                raise ValueError('O CSV contém um arquivo fora do inventário. Confira a raiz e o recorte.')
            groups[row['Grupo']].add(key)
    reference_groups = {frozenset(group) for group in truth}
    clear_groups = {frozenset(group) for group in groups.values()}
    ref = set().union(*reference_groups)
    observed = set().union(*clear_groups)
    skipped_sizes = {files[path][0] for path in skipped}
    known = {path for path in files if files[path][0] not in skipped_sizes}
    print(json.dumps({
        'arquivos': len(files), 'hashes_sha512': hashed,
        'falhas_inventario': len(issues), 'falhas_leitura': len(skipped),
        'arquivos_com_referencia_incompleta': len(files) - len(known),
        'grupos_iguais': reference_groups == clear_groups if not skipped and not issues else None,
        'VP': len(known & ref & observed), 'VN': len(known - ref - observed),
        'FP': len((observed - ref) & known), 'FN': len((ref - observed) & known),
    }, indent=2))


if __name__ == '__main__':
    main()
