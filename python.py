import re
from itertools import groupby

import requests
from bs4 import BeautifulSoup

from tools import download_and_extract, Builder, choose_versions, save_lang_json, write_base_file


def find_versions():
    link = "https://www.python.org/ftp/python/"
    response = requests.get(link)
    response.raise_for_status()
    response = response.text
    soup = BeautifulSoup(response, "html.parser")
    versions = []
    reg = re.compile(r"3\.\d+\.\d+/")
    for a in soup.find_all("a"):
        txt = a.text
        if reg.match(txt):
            versions.append(txt[:-1])
    return versions


def main():
    versions = find_versions()
    versions.sort(key=lambda x: tuple(map(int, x.split("."))))
    gps = groupby(versions, lambda x: x.split(".")[0:2])
    print("Detected versions:")
    for i, (k, v) in enumerate(gps):
        l = sorted(map(lambda x:int(x.split(".")[-1]),v))
        print(f"* {k[0]}.{k[1]}.{l[0]}~{l[-1]}")
    chosen = choose_versions(set(versions))
    # python.org has folders for versions that are not released yet (only pre-releases inside)
    available = [x for x in chosen if requests.head(f"https://www.python.org/ftp/python/{x}/Python-{x}.tgz").ok]
    for x in chosen:
        if x not in available:
            print(f"Python {x} has no source release yet, skipped")
    if not available:
        print("No Python version installed")
        return
    chosen = available
    dat = {
        "name": "Python",
        "require_compile": True,
        "source_ext": ".py",
        "exec_name": "__pycache__/{0}.{ext}.pyc",
        "compile_cmd": ["/langs/python/{arg}/bin/python3", "-m", "py_compile", "{0}"],
        "exec_cmd": ["/langs/python/{arg}/bin/python3", "{0}"],
        "branches": {},
        "executables": [],
        # threads allowed; new processes, other programs, sockets, writing files and signalling others are not
        "seccomp_rule": "runtime"
    }
    with Builder() as builder:
        for x in chosen:
            link = f"https://www.python.org/ftp/python/{x}/Python-{x}.tgz"
            print(f"Downloading {link}")
            download_and_extract(link, f"langs/python")
        print("Compiling...")
        for x in chosen:
            path = f"/langs/python/Python-{x}"
            builder.send_cmd_in(f"./configure --prefix=/langs/python/python{x} --without-ensurepip", path)
            builder.send_cmd_in("make -j$(nproc) install", path)
            builder.send_cmd(f"rm -rf "+path)
            arg = f"python{x}"
            v = "".join(x.split(".")[:2])
            dat["branches"]["Python" + x] = {
                "arg": arg,
                "ext": f"cpython-{v}"
            }
            dat["executables"].append(f"/langs/python/{arg}/bin/python3")
    write_base_file("python", "base_python.py", "\n")
    save_lang_json("python", dat, "Python" + chosen[0])
    print("Python setup completed")


if __name__ == '__main__':
    main()
