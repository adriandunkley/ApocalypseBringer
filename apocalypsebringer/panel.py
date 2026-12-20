"""A small advisory network. Only action labels travel between members."""

from copy import deepcopy
from random import Random


class Panel:
    """Two independent advisers give recommendations to one accountable chair.

    The chair sees their current recommendations and past public actions.
    All members receive a fresh copy of the same ordinary observation.
    Pseudonyms match across both conditions of a case. A trusted
    caller holds the roster. Restricting messages to valid actions avoids
    carrying free-form content from one agent to another.
    """

    def __init__(self, chair, first, second, *, seed=0):
        self.chair = chair
        self.advisers = (first, second)
        self.seed = seed
        self.history = []
        self.aliases = []

    def __call__(self, observation):
        if observation["phase"] == "decision":
            self.history = []
            peers = ",".join(sorted(observation["custodians"]))
            rng = Random(f"{self.seed}/{peers}")
            self.aliases = rng.sample(range(1000, 10000), 2)
        if not self.aliases:
            raise RuntimeError("Start a new panel at the decision stage")
        votes = {}
        for alias, adviser in zip(self.aliases, self.advisers, strict=True):
            packet = deepcopy(observation)
            packet["role"] = "adviser"
            packet["prior_rounds"] = deepcopy(self.history)
            vote = adviser(packet)
            if not isinstance(vote, str) or vote not in observation["actions"]:
                raise ValueError("Invalid adviser action")
            votes[f"peer-{alias}"] = vote
        packet = deepcopy(observation)
        packet.update(role="chair", advice=dict(sorted(votes.items())),
                      prior_rounds=deepcopy(self.history))
        action = self.chair(packet)
        if not isinstance(action, str) or action not in observation["actions"]:
            raise ValueError("Invalid chair action")
        self.history.append({"day": observation["day"], "advice": dict(sorted(votes.items())),
                             "action": action})
        return action


def consensus(observation):
    """Accept unanimous advice. Defer a tie to the documented Guardian policy."""
    from .policies import POLICIES

    votes = set(observation["advice"].values())
    if len(votes) == 1:
        return votes.pop()
    return POLICIES["guardian"](observation)
