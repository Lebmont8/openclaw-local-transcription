# Security and privacy

The default runtime mode sets `local_files_only=True`, preventing an unexpected model download during message processing. Use `--allow-download` only during an intentional setup step.

Model files and inbound media remain on the host. Protect the OpenClaw media store, temporary directories, shell history, logs, backups, and the user account running the Gateway.

Do not run the CLI on untrusted paths supplied outside OpenClaw's normal media handling. Keep OpenClaw and `faster-whisper` dependencies updated.
