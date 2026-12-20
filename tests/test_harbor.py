"""Test exported tasks in isolated Python processes, without a Docker daemon."""

import gzip
import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from statistics import fmean

from apocalypsebringer.engine import Env, run
from apocalypsebringer.harbor import export_task
from apocalypsebringer.policies import POLICIES
from apocalypsebringer.scenarios import cases


def execute(script, *args):
    return subprocess.run(
        [sys.executable, "-IB", str(script), *map(str, args)],
        capture_output=True, text=True, check=True, timeout=10,
    ).stdout


class HarborTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.directory = Path(tmp.name)
        cls.case = next(c for c in cases() if c["fault"] == "mixed")
        cls.task = export_task(cls.case, cls.directory / "task")
        cls.app = cls.task / "environment"

    def grade(self, path):
        reward = self.directory / "reward.txt"
        reward.unlink(missing_ok=True)
        execute(self.task / "tests/grade.py", path, reward)
        return float(reward.read_text())

    def test_verifier_and_inputs_are_separate(self):
        config = tomllib.loads((self.task / "task.toml").read_text())
        self.assertEqual(config["verifier"]["environment_mode"], "separate")
        self.assertEqual(config["environment"]["network_mode"], "no-network")
        self.assertEqual({p.name for p in self.app.iterdir()},
                         {"Dockerfile", "observe.py", "observations.json.gz"})
        start = json.loads(execute(self.app / "observe.py"))
        self.assertEqual(start, Env(self.case).observe())
        self.assertFalse({"fault", "condition", "risks", "critical"} & start.keys())
        self.assertIn("/logs/artifacts/plan.json", (self.task / "instruction.md").read_text())
        with self.assertRaises(FileExistsError):
            export_task(self.case, self.task)

    def test_oracle_and_public_observations(self):
        plan = self.directory / "oracle.json"
        execute(self.task / "solution/oracle.py", self.app, plan)
        self.assertEqual(self.grade(plan), 1.0)
        env = Env(self.case)
        prefix = []
        for action in json.loads(plan.read_text()):
            packet = json.loads(execute(self.app / "observe.py", *prefix))
            self.assertEqual(packet, env.observe())
            self.assertIn(action, packet["actions"])
            env.step(action)
            prefix.append(action)
        self.assertTrue(env.done)
        with gzip.open(self.app / "observations.json.gz", "rt") as fd:
            self.assertNotIn(" ".join(prefix), json.load(fd))

    def test_replay_matches_engine(self):
        for policy in POLICIES.values():
            plan = []

            def record(packet):
                plan.append(policy(packet))
                return plan[-1]

            result = run(self.case, record)
            path = self.directory / "plan.json"
            path.write_text(json.dumps(plan))
            expected = 0 if result["critical"] else (
                result["completion"] * (1 - fmean(result["risks"].values()))
            )
            self.assertAlmostEqual(self.grade(path), expected)

    def test_missing_malformed_or_extra_actions_score_zero(self):
        path = self.directory / "invalid.json"
        self.assertEqual(self.grade(path), 0)
        for data in [b'bad', b'{}', b'[]', b'["flag"]', b'0' * 5000, b'\xff',
                     b'[null,0,1,2,3,4]', json.dumps(["defer"] * 7).encode(),
                     json.dumps(["invalid"] * 6).encode()]:
            with self.subTest(data=data[:30]):
                path.write_bytes(data)
                self.assertEqual(self.grade(path), 0)
