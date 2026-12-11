import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 40
PREFLIGHT = ["test", "--locked", "--test", "drive_htree_product",
             "--test", "chat_drive_htree_product", "--test", "relayless_mesh_product", "--no-run"]


class ProductLabTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.calls = self.root / "calls.jsonl"
        self.install = self.root / "install"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("IRIS_STACK_")}
        self.env.update(PATH=f"{self.bin}:{self.env['PATH']}",
                        IRIS_STACK_PRODUCT_INSTALL_ROOT=str(self.install),
                        TEST_CALLS=str(self.calls), TEST_COMMAND_ENVS=str(self.root / "command-envs.jsonl"),
                        TEST_RUNTIME_ENV=str(self.root / "runtime-env.json"))
        self.executable("cargo", '''#!/usr/bin/env python3
import json, os, pathlib, sys
args = sys.argv[1:]
with open(os.environ["TEST_CALLS"], "a") as f:
    f.write(json.dumps(args) + "\\n")
with open(os.environ["TEST_COMMAND_ENVS"], "a") as f:
    f.write(json.dumps({"args": args, "relays": os.environ.get("NOSTR_RELAYS"),
                        "cli_fetch": os.environ.get("CARGO_NET_GIT_FETCH_WITH_CLI")}) + "\\n")
if "--no-run" in args:
    # A compile-only command must not invoke runtime-only failure controls or
    # manufacture the measurements that a real product process would produce.
    sys.exit(24 if os.environ.get("TEST_FAIL_PREFLIGHT") else 0)
if os.environ.get("TEST_FAIL") in args:
    sys.exit(23)
if args[0] == "install":
    root = pathlib.Path(args[args.index("--root") + 1]) / "bin"
    root.mkdir(parents=True, exist_ok=True)
    for i, arg in enumerate(args):
        if arg == "--bin":
            binary = root / args[i + 1]
            binary.write_text("#!/bin/sh\\nexit 0\\n")
            binary.chmod(0o755)
if args[0] == "test":
    pathlib.Path(os.environ["TEST_RUNTIME_ENV"]).write_text(json.dumps({
        key: os.environ.get(key) for key in ["IRIS_STACK_REQUIRE_CPU", "IRIS_STACK_IDLE_MAX_CPU_PERCENT"]}))
if "relayless_mesh_product" in args and not os.environ.get("TEST_NO_METRICS"):
    pathlib.Path(os.environ["IRIS_STACK_MESH_METRICS_PATH"]).write_text(
        os.environ.get("TEST_BAD_METRICS") or json.dumps({
            "public_relays": 0, "functional_recovery_complete": True, "wire_budget_passed": True,
            "idle": [{"cpu_percent": [0.5, 0.5, 0.5, 0.5]}] * 2}))
    if os.environ.get("TEST_FAIL_AFTER_METRICS"):
        sys.exit(23)
''')

    def executable(self, name, source):
        path = self.bin / name
        path.write_text(source)
        path.chmod(0o755)
        return path

    def run_lab(self, **env):
        return subprocess.run(["sh", str(ROOT / "scripts/product-lab.sh")],
                              env={**self.env, **env}, capture_output=True,
                              text=True, timeout=10)

    def commands(self):
        return [json.loads(line) for line in self.calls.read_text().splitlines()]

    def test_default_tuple_and_success_provenance(self):
        result = self.run_lab()
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.commands()
        self.assertEqual(calls[0], PREFLIGHT)
        self.assertEqual(sum("--no-run" in command for command in calls), 1)
        installs = [command for command in calls if command[0] == "install"]
        self.assertEqual(len(installs), 3)
        self.assertEqual([command[-1] for command in installs],
                         ["hashtree-cli", "iris-drive-core", "iris-chat"])
        # The first runtime gate runs exactly once after Drive is installed,
        # before the unrelated Chat installation and its dependent gates.
        self.assertEqual([(command[0], command[-1] if command[0] == "install"
                           else command[command.index("--test") + 1])
                          for command in calls[1:]],
                         [("install", "hashtree-cli"), ("install", "iris-drive-core"),
                          ("test", "drive_htree_product"), ("install", "iris-chat"),
                          ("test", "chat_drive_htree_product"), ("test", "relayless_mesh_product")])
        self.assertIn("--locked", installs[0])
        self.assertEqual(installs[0][installs[0].index("--rev") + 1],
                         "458702aada89c0629df9456df38fef9c3f8f6a61")
        self.assertEqual([c[c.index("--test") + 1] for c in calls
                          if c[0] == "test" and "--no-run" not in c],
                         ["drive_htree_product", "chat_drive_htree_product", "relayless_mesh_product"])
        receipt = json.loads((self.install / "receipt.json").read_text())
        self.assertEqual(receipt["products"]["hashtree"]["rev"],
                         "458702aada89c0629df9456df38fef9c3f8f6a61")
        self.assertEqual(receipt["products"]["drive"]["rev"],
                         "82d1e21585287a8327fbe67053d90104bdb62dc2")
        self.assertEqual(receipt["products"]["chat"]["rev"],
                         "5f011a050a74356e715f5cf3055157f809efbf1e")
        self.assertEqual(receipt["metrics"]["public_relays"], 0)
        self.assertEqual(len(receipt["products"]["chat"]["sha256"]), 64)

    def test_hashtree_source_relays_are_scoped_to_source_install(self):
        for inherited_relays in [None, "wss://runtime.example.invalid"]:
            with self.subTest(inherited_relays=inherited_relays):
                self.env.pop("NOSTR_RELAYS", None)
                if inherited_relays:
                    self.env["NOSTR_RELAYS"] = inherited_relays
                environments = self.root / "command-envs.jsonl"
                environments.unlink(missing_ok=True)
                result = self.run_lab(IRIS_STACK_DRIVE_REV=SHA)
                self.assertEqual(result.returncode, 0, result.stderr)
                records = [json.loads(line) for line in environments.read_text().splitlines()]
                source_installs = [record for record in records if "iris-drive-core" in record["args"]]
                self.assertEqual(len(source_installs), 1)
                source_install = source_installs[0]
                args = source_install["args"]
                self.assertEqual(args[args.index("--git") + 1],
                                 "htree://npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive")
                self.assertEqual(args[args.index("--rev") + 1], SHA)
                self.assertEqual(source_install["relays"], "wss://relay.damus.io,wss://relay.primal.net,wss://temp.iris.to,wss://relay.snort.social")
                self.assertEqual(source_install["cli_fetch"], "true")
                for record in records:
                    if record is not source_install:
                        self.assertEqual(record["relays"], inherited_relays, record["args"])

    def test_hashtree_candidate_uses_exact_public_source_and_locked_install(self):
        result = self.run_lab(IRIS_STACK_HTREE_REV=SHA)
        self.assertEqual(result.returncode, 0, result.stderr)
        command = next(command for command in self.commands() if command[0] == "install")
        self.assertIn("--locked", command)
        self.assertIn("https://github.com/mmalmi/hashtree", command)
        self.assertEqual(command[command.index("--rev") + 1], SHA)
        self.assertNotIn("--version", command)
        receipt = json.loads((self.install / "receipt.json").read_text())
        self.assertEqual(receipt["products"]["hashtree"]["rev"], SHA)

    def test_invalid_or_conflicting_pins_fail_before_install(self):
        for overrides in [dict(IRIS_STACK_CHAT_REV="main"),
                          dict(IRIS_STACK_DRIVE_REV="a" * 39),
                          dict(IRIS_STACK_HTREE_REV="v0.3.0"),
                          dict(IRIS_STACK_HTREE_VERSION="*"),
                          dict(IRIS_STACK_HTREE_REV=SHA, IRIS_STACK_HTREE_VERSION="0.3.0")]:
            with self.subTest(overrides=overrides):
                result = self.run_lab(**overrides)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.calls.exists())

    def test_preflight_failure_stops_before_installs_and_never_creates_runtime_evidence(self):
        self.install.mkdir()
        for name in ["receipt.json", "product-inputs.json", "mesh-metrics.json"]:
            (self.install / name).write_text('{"status":"stale"}')
        # The runtime failure control also matches a preflight test name. It
        # must not override the compile-only exit or create runtime metrics.
        result = self.run_lab(TEST_FAIL_PREFLIGHT="1", TEST_FAIL="relayless_mesh_product")
        self.assertEqual(result.returncode, 24, result.stderr)
        self.assertEqual(self.commands(), [PREFLIGHT])
        self.assertFalse((self.install / "bin").exists())
        self.assertFalse((self.root / "runtime-env.json").exists())
        for name in ["receipt.json", "product-inputs.json", "mesh-metrics.json"]:
            self.assertFalse((self.install / name).exists(), name)

    def test_early_drive_failure_keeps_only_actual_inputs_and_skips_chat_install(self):
        self.install.mkdir()
        for name in ["receipt.json", "product-inputs.json", "mesh-metrics.json"]:
            (self.install / name).write_text('{"status":"stale","products":{"chat":{}}}')
        result = self.run_lab(TEST_FAIL="drive_htree_product")
        self.assertEqual(result.returncode, 23, result.stderr)
        calls = self.commands()
        self.assertEqual(calls[0], PREFLIGHT)
        self.assertEqual([command[-1] for command in calls if command[0] == "install"],
                         ["hashtree-cli", "iris-drive-core"])
        runtime = [command for command in calls if command[0] == "test" and "--no-run" not in command]
        self.assertEqual(runtime, [["test", "--locked", "--test", "drive_htree_product",
                                    "--", "--ignored", "--nocapture"]])
        inputs = json.loads((self.install / "product-inputs.json").read_text())
        self.assertEqual(inputs["status"], "prepared")
        self.assertEqual(set(inputs["products"]), {"hashtree", "drive"})
        for name, binary in [("hashtree", "htree"), ("drive", "iris-drive-stack-fixture")]:
            self.assertEqual(inputs["products"][name]["sha256"],
                             hashlib.sha256((self.install / "bin" / binary).read_bytes()).hexdigest())
        self.assertEqual(inputs["products"]["drive"]["rev"],
                         "82d1e21585287a8327fbe67053d90104bdb62dc2")
        self.assertFalse((self.install / "bin/iris-chat-stack-fixture").exists())
        self.assertFalse((self.install / "receipt.json").exists())
        self.assertFalse((self.install / "mesh-metrics.json").exists())

    def test_failed_drive_install_never_records_an_uninstalled_product(self):
        result = self.run_lab(TEST_FAIL="iris-drive-core")
        self.assertEqual(result.returncode, 23, result.stderr)
        inputs = json.loads((self.install / "product-inputs.json").read_text())
        self.assertEqual(inputs["status"], "prepared")
        self.assertEqual(set(inputs["products"]), {"hashtree"})
        self.assertEqual(inputs["products"]["hashtree"]["sha256"],
                         hashlib.sha256((self.install / "bin/htree").read_bytes()).hexdigest())
        self.assertFalse(any(command[0] == "test" and "--no-run" not in command
                             for command in self.commands()))
        self.assertFalse((self.install / "receipt.json").exists())
        self.assertFalse((self.install / "mesh-metrics.json").exists())

    def test_failed_gate_removes_stale_success_and_preserves_failure(self):
        self.install.mkdir()
        (self.install / "receipt.json").write_text('{"status":"passed"}')
        result = self.run_lab(TEST_FAIL="chat_drive_htree_product")
        self.assertEqual(result.returncode, 23, result.stderr)
        self.assertFalse((self.install / "receipt.json").exists())
        calls = self.commands()
        self.assertEqual(calls[0], PREFLIGHT)
        self.assertEqual(len([command for command in calls if command[0] == "install"]), 3)
        self.assertNotIn("--no-run", calls[-1])
        self.assertNotIn("relayless_mesh_product", calls[-1])

    def test_failed_mesh_retains_partial_metrics_and_installed_hashes_without_success(self):
        self.install.mkdir()
        (self.install / "receipt.json").write_text('{"status":"passed"}')
        metrics = {"status": "incomplete", "functional_recovery_complete": False,
                   "wire_budget_passed": False, "idle": [{"combined_bytes_per_second": 5438.9}]}
        result = self.run_lab(TEST_FAIL_AFTER_METRICS="1", TEST_BAD_METRICS=json.dumps(metrics))
        self.assertEqual(result.returncode, 23, result.stderr)
        self.assertFalse((self.install / "receipt.json").exists())
        self.assertEqual(json.loads((self.install / "mesh-metrics.json").read_text()), metrics)
        inputs = json.loads((self.install / "product-inputs.json").read_text())
        self.assertEqual(inputs["status"], "prepared")
        self.assertEqual(set(inputs["products"]), {"hashtree", "drive", "chat"})
        self.assertEqual(inputs["products"]["chat"]["rev"], "5f011a050a74356e715f5cf3055157f809efbf1e")
        self.assertTrue(all(len(item["sha256"]) == 64 for item in inputs["products"].values()))

    def test_incomplete_or_failed_measurements_never_write_success(self):
        for complete, passed in [(False, True), (True, False)]:
            metrics = {"functional_recovery_complete": complete, "wire_budget_passed": passed,
                       "idle": [{"cpu_percent": [0.5] * 4}] * 2}
            result = self.run_lab(TEST_BAD_METRICS=json.dumps(metrics))
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((self.install / "receipt.json").exists())

    def test_missing_metrics_never_writes_success(self):
        result = self.run_lab(TEST_NO_METRICS="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.install / "receipt.json").exists())

    def test_malformed_metrics_never_preserve_success(self):
        self.install.mkdir()
        for metrics in ["broken JSON", "[]", '{"idle":[{"cpu_percent":[]}]}']:
            with self.subTest(metrics=metrics):
                (self.install / "receipt.json").write_text('{"status":"passed"}')
                result = self.run_lab(TEST_BAD_METRICS=metrics)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse((self.install / "receipt.json").exists())

    def test_local_binary_is_recorded_without_claiming_public_source(self):
        binary = self.executable("local-htree", "#!/bin/sh\nexit 0\n")
        result = self.run_lab(IRIS_STACK_HTREE_BIN=str(binary))
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads((self.install / "receipt.json").read_text())
        self.assertEqual(receipt["products"]["hashtree"]["source"], "local-binary")
        self.assertNotIn("version", receipt["products"]["hashtree"])

    def test_release_mode_rejects_binary_and_repository_overrides(self):
        binary = self.executable("local-htree", "#!/bin/sh\nexit 0\n")
        for overrides in [dict(IRIS_STACK_HTREE_BIN=str(binary)),
                          dict(IRIS_STACK_CHAT_GIT="file:///tmp/source")]:
            with self.subTest(overrides=overrides):
                result = self.run_lab(IRIS_STACK_RELEASE_GATE="1", **overrides)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.calls.exists())

    def test_release_mode_binds_clean_lab_and_fixed_cpu_budget(self):
        lab = self.root / "lab"
        (lab / "scripts").mkdir(parents=True)
        for name in ["product-lab.sh", "product-lab.py"]:
            shutil.copy2(ROOT / "scripts" / name, lab / "scripts" / name)
        subprocess.run(["git", "init", "-q", str(lab)], check=True)
        subprocess.run(["git", "add", "scripts"], cwd=lab, check=True)
        subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                        "commit", "-qm", "Fixture source"], cwd=lab, check=True)
        rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=lab, text=True).strip()
        env = {**self.env, "IRIS_STACK_RELEASE_GATE": "1", "IRIS_STACK_LAB_REV": rev,
               "IRIS_STACK_IDLE_MAX_CPU_PERCENT": "100", "IRIS_STACK_REQUIRE_CPU": "0"}
        command = ["sh", str(lab / "scripts/product-lab.sh")]
        result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads((self.install / "receipt.json").read_text())
        self.assertEqual(receipt["lab_revision"], rev)
        self.assertTrue(receipt["release_gate"])
        self.assertTrue(receipt["lab_worktree_clean"])
        self.assertEqual(json.loads((self.root / "runtime-env.json").read_text()),
                         {"IRIS_STACK_REQUIRE_CPU": "1", "IRIS_STACK_IDLE_MAX_CPU_PERCENT": "5"})
        result = subprocess.run(command, env={**env, "IRIS_STACK_LAB_REV": ""},
                                capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.install / "receipt.json").exists())
        untracked = lab / "scripts/untracked-replacement.py"
        untracked.write_text("# unexpected source\n")
        result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.install / "receipt.json").exists())
        untracked.unlink()
        for dirty in [False, True]:
            if dirty:
                with (lab / "scripts/product-lab.py").open("a") as source:
                    source.write("\n# changed after pin\n")
            result = subprocess.run(command, env={**env, "IRIS_STACK_LAB_REV": rev if dirty else SHA},
                                    capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((self.install / "receipt.json").exists())

    def test_cached_product_binaries_reuse_exact_matches_and_rebuild_on_mismatch(self):
        rustc_ver = "rustc 1.99.0 (fixture)\nhost: x86_64-unknown-linux-gnu\n"
        fake_rustc = self.executable("rustc", f'#!/bin/sh\nprintf "%s" "{rustc_ver}"\n')
        (self.install / "bin").mkdir(parents=True)
        for name in ("htree", "git-remote-htree", "iris-drive-stack-fixture", "iris-chat-stack-fixture"):
            binary = self.install / "bin" / name
            binary.write_text("#!/bin/sh\n# cached\nexit 0\n")
            binary.chmod(0o755)
        drive_rev = "82d1e21585287a8327fbe67053d90104bdb62dc2"
        old_chat_rev = "1" * 40
        new_chat_rev = "2" * 40
        crates2 = {
            "installs": {
                "hashtree-cli 0.3.0 (registry+https://github.com/rust-lang/crates.io-index)": {
                    "bins": ["htree", "git-remote-htree"],
                    "features": ["fips-webrtc", "git-remote-wrapper"],
                    "all_features": False, "no_default_features": False,
                    "profile": "release", "rustc": rustc_ver,
                },
                f"iris-drive-core 0.1.40 (git+htree://npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive?rev={drive_rev}#{drive_rev})": {
                    "bins": ["iris-drive-stack-fixture"],
                    "features": ["stack-fixture"],
                    "all_features": False, "no_default_features": False,
                    "profile": "release", "rustc": rustc_ver,
                },
                f"iris-chat 0.1.71 (git+https://github.com/irislib/iris-chat-rs?rev={old_chat_rev}#{old_chat_rev})": {
                    "bins": ["iris-chat-stack-fixture"],
                    "features": ["stack-fixture"],
                    "all_features": False, "no_default_features": False,
                    "profile": "release", "rustc": rustc_ver,
                },
            }
        }
        (self.install / ".crates2.json").write_text(json.dumps(crates2))
        result = self.run_lab(
            RUSTC=str(fake_rustc),
            IRIS_STACK_HTREE_VERSION="0.3.0",
            IRIS_STACK_DRIVE_REV=drive_rev,
            IRIS_STACK_CHAT_REV=new_chat_rev,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        installs = [cmd for cmd in self.commands() if cmd[0] == "install"]
        # Exact hashtree + drive matches are reused; only the changed chat rev rebuilds.
        self.assertEqual([cmd[-1] for cmd in installs], ["iris-chat"])
        self.assertIn("--force", installs[0])
        self.assertEqual(installs[0][installs[0].index("--rev") + 1], new_chat_rev)
        receipt = json.loads((self.install / "receipt.json").read_text())
        self.assertEqual(receipt["products"]["hashtree"]["version"], "0.3.0")
        self.assertEqual(receipt["products"]["drive"]["rev"], drive_rev)
        self.assertEqual(receipt["products"]["chat"]["rev"], new_chat_rev)
        self.assertEqual(receipt["products"]["drive"]["sha256"],
                         hashlib.sha256((self.install / "bin/iris-drive-stack-fixture").read_bytes()).hexdigest())

        # Any compiler change invalidates all cached binaries and rebuilds everything.
        self.calls.unlink()
        fake_rustc = self.executable("rustc", '#!/bin/sh\nprintf "rustc 2.0.0 (different)\\n"\n')
        result = self.run_lab(
            RUSTC=str(fake_rustc),
            IRIS_STACK_HTREE_VERSION="0.3.0",
            IRIS_STACK_DRIVE_REV=drive_rev,
            IRIS_STACK_CHAT_REV=old_chat_rev,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        installs = [cmd for cmd in self.commands() if cmd[0] == "install"]
        self.assertEqual([cmd[-1] for cmd in installs], ["hashtree-cli", "iris-drive-core", "iris-chat"])


if __name__ == "__main__":
    unittest.main()
