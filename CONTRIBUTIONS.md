# Individual work and attribution

Arailym Maxalamova, S23068314. The starting application, tests and load generator came from the CSS4004 lab reference. The visible Git history starts with bb8ff7f (reference import) and 43b853a (endterm workflow). The endterm and endterm-pre-defense tags identify the same checkpoint.

I configured the local stack, expanded the database to three nodes, ran payment, concurrency, receipt and failure experiments, checked persistence and saved raw measurements. The retry test exposed an HTTP status mismatch. I applied and pushed the correction in app/main.py (802b977) and reran the suite. The first failure is retained. The measured working tree included a Compose change.

I used ChatGPT/Codex for troubleshooting, command suggestions, interpreting results, drafting documents, slides and rehearsal material, and generating packaging and demonstration helpers. The new helper scripts are separate from the original measurement runs. The student is responsible for review, verification and individual defense. No earlier commits or missing benchmarks were reconstructed.
