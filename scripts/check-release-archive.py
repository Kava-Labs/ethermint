"""Smoke-test the native release binary and the files shipped alongside it."""

import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile


def main():
    dist, tag, commit, go_version = sys.argv[1:]
    system = platform.system()
    arch = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}[platform.machine().lower()]
    arch_label = "x86_64" if arch == "amd64" else arch
    windows = system == "Windows"
    suffix = "zip" if windows else "tar.gz"
    version = tag.removeprefix("v")
    filename = f"ethermint_{version}_{system}_{arch_label}.{suffix}"
    dist = Path(dist)
    checksums = {name: digest for digest, name in
                 (line.split() for line in (dist / "checksums.txt").read_text().splitlines())}
    with (dist / filename).open("rb") as stream:
        if checksums[filename] != hashlib.file_digest(stream, "sha256").hexdigest():
            raise ValueError(f"Invalid checksum for {filename}")

    binary = "bin/ethermintd.exe" if windows else "bin/ethermintd"
    expected = {"README.md", "LICENSE", "CHANGELOG.md", binary}
    with tempfile.TemporaryDirectory() as tmp:
        executable = Path(tmp) / Path(binary).name
        if windows:
            with zipfile.ZipFile(dist / filename) as archive:
                if sorted(archive.namelist()) != sorted(expected):
                    raise ValueError(f"Unexpected contents in {filename}")
                with archive.open(binary) as src, executable.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
        else:
            with tarfile.open(dist / filename) as archive:
                if sorted(archive.getnames()) != sorted(expected):
                    raise ValueError(f"Unexpected contents in {filename}")
                member = archive.getmember(binary)
                if not member.isfile() or not member.mode & 0o111:
                    raise ValueError(f"Missing executable in {filename}")
                with archive.extractfile(member) as src, executable.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                executable.chmod(member.mode & 0o777)

        info = json.loads(subprocess.check_output([str(executable), "version", "--long", "--output", "json"]))
        values = {"name": "ethermint", "server_name": "ethermintd", "version": version, "commit": commit,
                  "go": f"go version go{go_version} {system.lower()}/{arch}"}
        for field, expected_value in values.items():
            if info[field] != expected_value:
                raise ValueError(f"{filename} {field}: {info[field]!r} != {expected_value!r}")
        home = str(Path(tmp) / "node")
        init = subprocess.run([str(executable), "init", "archive-smoke", "--chain-id", "ethermint_9000-1",
                               "--home", home], capture_output=True, text=True)
        if init.returncode:
            raise RuntimeError(init.stderr or init.stdout)
        subprocess.run([str(executable), "validate-genesis", "--home", home], check=True)
        print(f"{filename} verified at {commit} with {info['go']}")


if __name__ == "__main__":
    main()
