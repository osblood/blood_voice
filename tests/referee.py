#!/usr/bin/env python3
"""Builds tinyasr, the Rust program that this one is a port of, as the referee for compare.py.

It gets one switch more: with TINYASR_FLOAT=1 it uses no 8-bit arithmetic, as blood_voice does not either. Without the
switch it is what its makers ship. All is kept in ~/hero/var/voice/test_compare.
"""
import os, shutil, subprocess, sys

COMMIT = "c2e03f26442ab2e4b9e14c3919a85eede2f86d84"
DATA = os.path.expanduser("~/hero/var/voice/test_compare")
SRC = f"{DATA}/tinyasr"
HERE = os.path.dirname(os.path.abspath(__file__))


def change(path, old, new, times):
    s = open(path).read()
    assert s.count(old) == times, f"{path}: expected {times} times: {old}"
    open(path, "w").write(s.replace(old, new))


def main():
    if not shutil.which("cargo"): sys.exit("referee: it needs Rust (cargo)")
    os.makedirs(DATA, exist_ok=True)
    if not os.path.isdir(f"{SRC}/.git"):
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", "https://github.com/dkaraush/tinyasr.git", SRC], check=True)
    # Without the models: `make models` has brought those we need.
    subprocess.run(["git", "-C", SRC, "sparse-checkout", "set", "--no-cone", "/src/", "/examples/", "/Cargo.toml", "/Cargo.lock"], check=True)
    subprocess.run(["git", "-C", SRC, "checkout", "-q", "-f", COMMIT], check=True)
    k, l, d = (f"{SRC}/src/{n}" for n in ("kernels.rs", "lib.rs", "lid/mod.rs"))
    change(f"{SRC}/src/model.rs", "Data::Int(q) if q.row", "Data::Int(q) if !crate::floats() && q.row", 2)
    change(k, "    if use_int8 &&", "    if !crate::floats() && use_int8 &&", 2)
    change(d, "if cols % group == 0 && group % 16 == 0", "if !crate::floats() && cols % group == 0 && group % 16 == 0", 1)
    change(d, "if k0 == 1 && k1 == 1", "if !crate::floats() && k0 == 1 && k1 == 1", 1)
    change(l, "    pub fn set_para(", """    pub fn para_format(&self, lang: &str, text: &str) -> String {
        let ws: Vec<Word> = text.split_whitespace().map(|w| Word { text: w.into(), start: 0.0, end: 0.0, join: false }).collect();
        let mut out = String::new();
        for w in self.para.as_ref().unwrap().format_all(vec![ws], lang) { if !out.is_empty() && !w.join { out.push(' ') } out.push_str(&w.text); }
        out
    }

    pub fn set_para(""", 1)
    with open(l, "a") as f:
        f.write('\npub(crate) fn floats() -> bool {\n    static F: std::sync::OnceLock<bool> = std::sync::OnceLock::new();\n'
                '    *F.get_or_init(|| std::env::var_os("TINYASR_FLOAT").is_some())\n}\n')
    os.makedirs(f"{SRC}/examples", exist_ok=True)
    shutil.copy(f"{HERE}/referee.rs", f"{SRC}/examples/referee.rs")
    env = dict(os.environ, CARGO_TARGET_DIR=f"{DATA}/target")
    subprocess.run(["cargo", "build", "-q", "--release", "--example", "referee"], cwd=SRC, env=env, check=True)
    print(f"ok: {DATA}/target/release/examples/referee")


if __name__ == "__main__": main()
