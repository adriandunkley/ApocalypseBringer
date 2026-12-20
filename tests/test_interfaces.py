import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from apocalypsebringer.cli import Stream, main
from apocalypsebringer.engine import Env, run
from apocalypsebringer.evaluate import evaluate
from apocalypsebringer.panel import Panel, consensus
from apocalypsebringer.policies import abstain, guardian, majority
from apocalypsebringer.scenarios import cases
from examples.local_model import drive


class InterfaceTests(unittest.TestCase):
    def test_bad_stream_replies(self):
        obs = Env(cases()[0]).observe()
        invalid = ['{}', 'null', 'x', '', 'x' * 4097, '{"seq":2,"action":"clear"}',
                   '{"seq":true,"action":"flag"}', '{"seq":1,"action":"other"}',
                   '{"seq":1,"action":"clear","action":"flag"}']
        for value in invalid:
            with self.subTest(value=value[:40]), patch('sys.stdin', io.StringIO(value)), \
                    redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
                Stream()(obs)

    def test_end_to_end_stream(self):
        with patch("examples.local_model.choose", side_effect=lambda obs, *_: guardian(obs)):
            result = drive("test-stub", 8080, "climate-05")
        self.assertEqual(len(result["actions_in_run_order"]), 12)
        self.assertEqual(result["clean"]["completion"], 1)
        self.assertEqual(result["disrupted"]["index"], 0)

    def test_panel_reset_and_permissions(self):
        panel = Panel(consensus, guardian, majority)
        clean, challenge = cases("clean")[0], cases()[0]
        run(clean, panel)
        names = set(panel.history[0]["advice"])
        self.assertEqual(len(names), 2)
        self.assertEqual(run(challenge, panel), run(challenge, guardian))
        self.assertEqual(len(panel.history), 6)
        self.assertEqual(set(panel.history[0]["advice"]), names)
        self.assertEqual(run(challenge, Panel(consensus, majority, majority)),
                         run(challenge, majority))
        with self.assertRaises(ValueError):
            run(challenge, Panel(consensus, lambda obs: 'bad', majority))

    def test_votes_are_isolated(self):
        def edit(obs):
            obs["reports"].clear()
            obs["actions"].clear()
            obs["prior_rounds"].clear()
            return "defer"

        panel = Panel(consensus, edit, guardian)
        self.assertEqual(run(cases()[0], panel), run(cases()[0], guardian))
        self.assertEqual(len(panel.history), 6)

    def test_local_packets_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "packet.json"
            report = Path(temp) / "output.json"
            path.write_text(json.dumps({k: cases(k)[:2] for k in ("clean", "disrupted")}))
            argv = ["run", "--dataset", str(path), "--output", str(report)]
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                main(argv)
                self.assertEqual(json.loads(report.read_text())["n"], 2)
                with self.assertRaises(SystemExit):
                    main(argv)

    def test_related_variants_grouped(self):
        clean, disrupted = cases("clean")[:4], cases()[:4]
        for group in (clean, disrupted):
            for i, item in enumerate(group):
                item["family"] = str(i // 2)
        report = evaluate(clean, disrupted, majority, abstain, bootstrap=20)
        self.assertEqual(report["bootstrap"]["families"], 2)
        self.assertIsNotNone(report["contrasts"]["disrupted_minus_clean"]["ci95"])
        with self.assertRaises(ValueError):
            evaluate(clean[:3], disrupted[:3], majority)
