#!/usr/bin/env python3
"""Virtual filesystem — inodes, directories, file operations."""
import time, sys

class Inode:
    _next_id = 1
    def __init__(self, is_dir=False, size=0):
        self.id = Inode._next_id; Inode._next_id += 1
        self.is_dir = is_dir; self.size = size
        self.created = time.time(); self.modified = time.time()
        self.data = "" if not is_dir else None
        self.entries = {} if is_dir else None

class VFS:
    def __init__(self):
        self.root = Inode(is_dir=True)
        self.cwd = self.root; self.cwd_path = "/"
    def _resolve(self, path):
        if path == "/": return self.root
        parts = [p for p in path.strip("/").split("/") if p]
        node = self.root if path.startswith("/") else self.cwd
        for p in parts:
            if p == "..": continue
            if not node.is_dir or p not in node.entries: return None
            node = node.entries[p]
        return node
    def mkdir(self, path):
        parent_path = "/".join(path.rstrip("/").split("/")[:-1]) or "/"
        name = path.rstrip("/").split("/")[-1]
        parent = self._resolve(parent_path)
        if not parent or not parent.is_dir: return f"Error: {parent_path} not a directory"
        if name in parent.entries: return f"Error: {name} exists"
        parent.entries[name] = Inode(is_dir=True)
        return f"mkdir: {path}"
    def touch(self, path, content=""):
        parent_path = "/".join(path.rstrip("/").split("/")[:-1]) or "/"
        name = path.rstrip("/").split("/")[-1]
        parent = self._resolve(parent_path)
        if not parent: return f"Error: {parent_path} not found"
        if name in parent.entries:
            parent.entries[name].modified = time.time()
        else:
            f = Inode(size=len(content)); f.data = content
            parent.entries[name] = f
        return f"touch: {path}"
    def ls(self, path="/"):
        node = self._resolve(path)
        if not node: return f"Error: {path} not found"
        if not node.is_dir: return f"{path} (file, {node.size}b)"
        items = []
        for name, inode in sorted(node.entries.items()):
            t = "d" if inode.is_dir else "f"
            items.append(f"  {t} {name:>20} {inode.size:>6}b  inode={inode.id}")
        return f"{path}:\n" + "\n".join(items) if items else f"{path}: (empty)"
    def cat(self, path):
        node = self._resolve(path)
        if not node: return f"Error: {path} not found"
        if node.is_dir: return f"Error: {path} is a directory"
        return node.data
    def stat(self, path):
        node = self._resolve(path)
        if not node: return f"Error: {path} not found"
        return f"inode={node.id} {'dir' if node.is_dir else 'file'} size={node.size}"

if __name__ == "__main__":
    vfs = VFS()
    for cmd in [vfs.mkdir("/home"), vfs.mkdir("/home/user"), vfs.mkdir("/etc"),
                vfs.touch("/etc/config", "key=value\n"), vfs.touch("/home/user/hello.txt", "Hello, World!")]:
        print(cmd)
    print(f"\n{vfs.ls('/')}")
    print(f"\n{vfs.ls('/home/user')}")
    print(f"\ncat /etc/config: {vfs.cat('/etc/config')}")
    print(f"stat /home: {vfs.stat('/home')}")
