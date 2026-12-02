# Repository maintenance brief

Maintain the Python training lab and Django portal under `portal/`. Keep its training fixtures separate from operational data and credentials. GitHub runs CodeQL for Python. Dependabot checks `portal/requirements.txt` and GitHub Actions weekly. The dependency review workflow checks pull requests for new high or critical vulnerabilities.
