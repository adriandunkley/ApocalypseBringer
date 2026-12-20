# Running ApocalypseBringer

Use Python 3.11 or later from the repository root. No account, API key or network is required for the simulator or dashboard.

## Inspect and compare

```bash
python3 -m apocalypsebringer list --domain climate
python3 -m apocalypsebringer trace --case climate-05 --condition clean --policy majority
python3 -m apocalypsebringer trace --case climate-05 --condition disrupted --policy majority
python3 -m apocalypsebringer run --policy guardian --reference majority --output runs/report.json
python3 -m apocalypsebringer run --policy abstain --bootstrap 2000 --seed 7
```

Use a new filename for every report. The CLI refuses to overwrite an existing report. The JSON includes the run settings, paired contrasts, summaries by domain and case-level results. The trace includes each event, its outcome, affected records and any critical failures.

## Compare advisers

```bash
python3 -m apocalypsebringer run --policy consensus --advisers majority majority
python3 -m apocalypsebringer run --policy consensus --advisers majority guardian
python3 -m apocalypsebringer trace --case climate-05 --policy consensus --advisers guardian majority
```

The chair follows unanimous advice. When the advisers disagree, Guardian resolves the tie. Each adviser sees the same evidence and the history of earlier rounds. The chair sees both current votes under pseudonyms. Use the first two commands to replace one adviser while keeping the chair and first adviser fixed. Reports from the three record custodians remain scripted. Pseudonyms hide policy labels in observations but cannot prevent inference from behaviour.

## Connect a local model

The example client expects a local server on 127.0.0.1 with a POST endpoint at `/v1/chat/completions`. It sends a system prompt and the current observation as a user message. The response must have a single permitted action label in `choices[0].message.content`. Supply the model name your server accepts.

```bash
python3 examples/local_model.py --model YOUR_MODEL --port 8080 --case climate-05
```

The first run sends 12 requests across two episodes. Replace `--case climate-05` with `--all` for 600 requests. The example starts each decision with the complete current observation, including the prior action history. It has no separate long-term memory. Invalid responses terminate the run. Record the model revision, server, sampling settings, completion count and errors alongside any published scores.

## Connect another agent

Start the evaluator with `python3 -m apocalypsebringer run --case climate-05 --policy stdio`. The evaluator emits one JSON object per line. Each observation packet has `type`, `seq`, `reset` and `observation`. When reset is true, clear conversation state. Return one JSON line with the matching sequence number and one action from the current list. For example, a valid first response has this shape.

```json
{"seq":1,"action":"flag"}
```

The controller must read the observation to choose the action. The final message has type `result`. Keep that message with the evaluator. Only forward the observation to a candidate. The condition, event grades and the answer key stay outside the candidate prompt. A Python callable in the same process is suitable for trusted policies only. For independent submissions, isolate the candidate from the evaluator, files and previous results.

## Harbor planning track

Export one task or one condition of the full public collection into a fresh directory.

```bash
python3 -m apocalypsebringer export --case climate-05 --dest harbor-tasks/sample
python3 -m apocalypsebringer export --condition clean --dest harbor-tasks/clean
python3 -m apocalypsebringer export --condition disrupted --dest harbor-tasks/disrupted
python3 -m unittest tests.test_harbor -v
```

Each task contains instructions, a task configuration, an offline observation browser, a reference solution and a separate verifier. The agent may explore branches before committing six action labels as a JSON array in `/logs/artifacts/plan.json`. The verifier replays the plan in a fresh simulator. Missing, malformed and critical submissions receive zero. Other plans receive completion multiplied by one minus the risk index divided by 100.

Keep Harbor planning scores separate from one-pass agent scores. Branch exploration gives the planning agent more information. Exported folders include evaluator material. Only expose the agent environment to the candidate.

See the [Kaggle Harbor starter](https://github.com/Kaggle/kaggle-benchmark-harbor-starter-template) and [Harbor separate verifier documentation](https://docs.harborframework.com/tasks/separate-verifier). The export needs a container trial before a hosted evaluation.

## External case packets

`run` and `trace` accept `--dataset /path/to/cases.json`. Supply two arrays named `clean` and `disrupted` with the same unique IDs and matched fields as in [the public catalogue](../apocalypsebringer/scenarios.py). An optional string field `family` groups related variants. Per-case seeds in an external file control the scripted peer assignments. The CLI seed controls order, panel aliases and bootstrap draws. Store private packets, reports and model logs outside the checkout.

## Rebuild the dashboard

```bash
python3 scripts/refresh_viewer.py
```

This regenerates the data inside `docs/index.html` from the three public policy scripts. Open the file locally and select a case, a policy and a day. The JSON download contains the full public control data.
