"""Optional AI-assisted checks: does a cited source passage support the claim that cites it?

Off by default (``csf-verify check --ai``). Findings are ``layer: ai-advisory`` and never change
or remove a deterministic finding. The model sees only one claim and the one passage its
citation points to. Providers are adapters (``ai/adapters``); nothing else talks to a network.
"""
