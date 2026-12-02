#!/usr/bin/env python3
"""Install exact product sources and run the process tests owned by this lab."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_SOURCES = {
    "hashtree": "https://github.com/mmalmi/hashtree",
    "drive": "htree://npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive",
    "chat": "https://github.com/irislib/iris-chat-rs",
}
PRODUCTS = [
    ("hashtree", "HTREE", "hashtree-cli", "fips-webrtc,git-remote-wrapper", ["htree", "git-remote-htree"], ""),
    ("drive", "DRIVE", "iris-drive-core", "stack-fixture", ["iris-drive-stack-fixture"], "82d1e21585287a8327fbe67053d90104bdb62dc2"),
    ("chat", "CHAT", "iris-chat", "stack-fixture", ["iris-chat-stack-fixture"], "5f011a050a74356e715f5cf3055157f809efbf1e"),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def current_rustc_version(env):
    try:
        return subprocess.check_output(
            [env.get("RUSTC", "rustc"), "-Vv"], env=env, text=True, timeout=30
        )
    except (OSError, subprocess.SubprocessError):
        return ""


def source_matches(source_spec, version, product_provenance):
    if "version" in product_provenance:
        return (
            version == product_provenance["version"]
            and source_spec == "registry+https://github.com/rust-lang/crates.io-index"
        )
    expected_prefix = f"git+{product_provenance['source']}"
    expected_suffix = f"#{product_provenance['rev']}"
    if not (source_spec.startswith(expected_prefix) and source_spec.endswith(expected_suffix)):
        return False
    middle = source_spec[len(expected_prefix):-len(expected_suffix)]
    return middle == "" or middle == f"?rev={product_provenance['rev']}"


def cached_install_matches(install, package, features, binaries, product_provenance, rustc_version):
    if not rustc_version:
        return False
    metadata_path = install / ".crates2.json"
    if not metadata_path.is_file() or metadata_path.is_symlink():
        return False
    try:
        installs = json.loads(metadata_path.read_text()).get("installs", {})
    except (OSError, ValueError, AttributeError):
        return False
    if not isinstance(installs, dict):
        return False
    expected_features = {item for item in features.split(",") if item}
    for key, meta in installs.items():
        if not isinstance(meta, dict):
            continue
        match = re.fullmatch(r"(\S+) (\S+) \((.+)\)", key)
        if not match:
            continue
        pkg, ver, src = match.groups()
        if pkg != package or not source_matches(src, ver, product_provenance):
            continue
        if meta.get("rustc") != rustc_version:
            continue
        if meta.get("profile") != "release" or meta.get("all_features") or meta.get("no_default_features"):
            continue
        if set(meta.get("features") or []) != expected_features:
            continue
        if not set(binaries).issubset(set(meta.get("bins") or [])):
            continue
        if all(
            (install / "bin" / item).is_file()
            and not (install / "bin" / item).is_symlink()
            and os.access(install / "bin" / item, os.X_OK)
            for item in binaries
        ):
            return True
    return False


def main():
    env = os.environ.copy()
    install = Path(env.get("IRIS_STACK_PRODUCT_INSTALL_ROOT", ROOT / "target/product-lab")).resolve()
    install.mkdir(parents=True, exist_ok=True)
    receipt_path, metrics_path = install / "receipt.json", install / "mesh-metrics.json"
    inputs_path = install / "product-inputs.json"
    # A previous success must never survive a failed invocation at this location.
    receipt_path.unlink(missing_ok=True)
    metrics_path.unlink(missing_ok=True)
    inputs_path.unlink(missing_ok=True)
    env["IRIS_STACK_MESH_METRICS_PATH"] = str(metrics_path)
    release = env.get("IRIS_STACK_RELEASE_GATE") == "1"
    if release:
        env["IRIS_STACK_REQUIRE_CPU"] = "1"
        env["IRIS_STACK_IDLE_MAX_CPU_PERCENT"] = "5"
    plans = []
    for name, key, package, features, binaries, default_rev in PRODUCTS:
        prefix = f"IRIS_STACK_{key}"
        binary_key = prefix + ("_BIN" if name == "hashtree" else "_FIXTURE_BIN")
        binary = env.get(binary_key, "")
        source = env.get(prefix + "_GIT") or PUBLIC_SOURCES[name]
        rev = env.get(prefix + "_REV") or default_rev
        version = env.get("IRIS_STACK_HTREE_VERSION", "") if name == "hashtree" else ""
        require(not (version and rev), "Select htree_rev or htree_version, not both")
        if not rev and not version and name == "hashtree":
            rev = "458702aada89c0629df9456df38fef9c3f8f6a61"
        require(not rev or re.fullmatch(r"[0-9a-f]{40}", rev), f"{prefix}_REV must be an exact 40-character commit")
        require(not version or re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?", version), "htree_version must be one exact version")
        if release:
            require(not binary, "Release gates install public sources; local binary overrides are not allowed")
            require(source == PUBLIC_SOURCES[name], "Release gates require the canonical public product source")
        provenance = {"source": "local-binary"} if binary else (
            {"source": "crates.io", "version": version} if version else {"source": source, "rev": rev})
        plans.append((name, package, features, binaries, binary_key, binary, provenance))

    lab_revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, text=True).strip())
    expected_lab = env.get("IRIS_STACK_LAB_REV", "")
    require(not release or re.fullmatch(r"[0-9a-f]{40}", expected_lab), "Release gates require an exact IRIS_STACK_LAB_REV")
    require(not expected_lab or lab_revision == expected_lab, "Lab checkout does not match the requested revision")
    require(not release or not dirty, "Release gate lab sources must be clean")
    # Catch lab fixture compile failures before installing any product. Later
    # runtime tests reuse these executables from the same Cargo target cache.
    subprocess.run(["cargo", "test", "--locked", "--test", "drive_htree_product",
                    "--test", "chat_drive_htree_product", "--test", "relayless_mesh_product",
                    "--no-run"], cwd=ROOT, check=True, env=env)
    env["PATH"] = str(install / "bin") + os.pathsep + env["PATH"]
    rustc_version = current_rustc_version(env) if (install / ".crates2.json").is_file() else ""
    products = {}
    provenance = {"schema_version": 1, "lab_revision": lab_revision,
                  "lab_worktree_clean": not dirty, "release_gate": release, "products": products}
    for name, package, features, binaries, binary_key, binary, product_provenance in plans:
        if not binary:
            if cached_install_matches(install, package, features, binaries, product_provenance, rustc_version):
                print(f"Reusing cached {package} binary from {install / 'bin'}")
            else:
                had_existing = False
                for item in binaries:
                    existing_bin = install / "bin" / item
                    if existing_bin.exists() or existing_bin.is_symlink():
                        existing_bin.unlink()
                        had_existing = True
                if product_provenance["source"].startswith("htree://") and not (install / "bin/git-remote-htree").is_file():
                    subprocess.run(["cargo", "install", "--locked", "--root", str(install), "--version", "=0.3.0", "--bin", "git-remote-htree", "git-remote-htree"], check=True, env=env)
                command = ["cargo", "install", "--locked", "--root", str(install)]
                if had_existing:
                    command.append("--force")
                command += (["--version", "=" + product_provenance["version"]] if "version" in product_provenance else ["--git", product_provenance["source"], "--rev", product_provenance["rev"]])
                command += ["--features", features]
                for item in binaries:
                    command += ["--bin", item]
                command.append(package)
                install_env = {**env, "CARGO_NET_GIT_FETCH_WITH_CLI": "true"}
                if product_provenance["source"].startswith("htree://"):
                    # Locate the public source announcement without changing product runtime relays.
                    install_env["NOSTR_RELAYS"] = "wss://relay.damus.io,wss://relay.primal.net,wss://temp.iris.to,wss://relay.snort.social"
                subprocess.run(command, check=True, env=install_env)
            binary = str(install / "bin" / binaries[0])
        require(os.access(binary, os.X_OK), f"Product binary is not executable: {binary}")
        env[binary_key] = str(Path(binary).resolve())
        digest = hashlib.sha256()
        with open(binary, "rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        products[name] = {**product_provenance, "sha256": digest.hexdigest()}

        # Record only binaries already installed and hashed, including on early
        # failure. A prepared input record is never a successful gate receipt.
        inputs_path.write_text(json.dumps({**provenance, "status": "prepared"}, indent=2) + "\n")
        if name == "drive":
            # This gate needs only HTree and Drive. Fail before installing Chat,
            # then continue the remaining gates without repeating this one.
            subprocess.run(["cargo", "test", "--locked", "--test", "drive_htree_product",
                            "--", "--ignored", "--nocapture"], cwd=ROOT, check=True, env=env)

    for gate in ["chat_drive_htree_product", "relayless_mesh_product"]:
        subprocess.run(["cargo", "test", "--locked", "--test", gate, "--", "--ignored", "--nocapture"], cwd=ROOT, check=True, env=env)
    metrics = json.loads(metrics_path.read_text())
    require(isinstance(metrics, dict) and isinstance(metrics.get("idle"), list)
            and len(metrics["idle"]) == 2
            and all(isinstance(sample, dict) and isinstance(sample.get("cpu_percent"), list)
                    and len(sample["cpu_percent"]) == 4 for sample in metrics["idle"]),
            "Malformed mesh resource measurements")
    require(metrics.get("functional_recovery_complete") is True
            and metrics.get("wire_budget_passed") is True,
            "Incomplete or failed mesh measurements")
    receipt = {**provenance, "status": "passed", "metrics": metrics}
    temporary = receipt_path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(receipt, indent=2) + "\n")
    temporary.replace(receipt_path)
    print(f"Product gate receipt: {receipt_path}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode if error.returncode >= 0 else 128 - error.returncode)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
