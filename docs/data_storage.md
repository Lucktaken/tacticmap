# Persistent data and backup policy

Raw downloads are stored under `data/raw/`; normalized events under `data/interim/`; feature tables under `data/processed/`; fitted caches under `artifacts/model/`. These directories are ignored by Git. Manifests record immutable source versions, URLs, byte counts and SHA-256, and download receipts detect altered caches. Downloads are atomically replaced only after completion and provider checks where available.

The default backup is a separate persistent tree, `../research_backups/tacticmap-data`, relative to the checkout. Every copied file is verified by its complete SHA-256. It is a local recovery copy on the same drive, not protection against drive failure. Final workflow documentation will include an explicit backup/restore command and verified backup manifest. Research findings, small summary tables, configurations and code are versioned through the pull request.

Colab, if needed, is compute only. Mount persistent storage or upload verified inputs; save/checkpoint outputs there, then synchronize important data, results, environment versions and checksums back to persistent local storage before ending the runtime. Do not put credentials into notebooks or publish restricted raw event records.

Source terms are preserved locally with the data. Wyscout's current retrieved API license field must be reported as returned, not inferred from third-party descriptions. StatsBomb data are used for noncommercial research and are not redistributed through this repository; published analysis must include attribution and the required brand logo. This project does not grant commercial reuse rights to third-party data.
