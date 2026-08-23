# SecMind v0.8.2 evaluation CLI

Run from the repository root:

```powershell
python -m tools.evaluation --help
```

Available commands are `plan`, `seal`, `verify`, `score`, and `aggregate`.
The wrapper adds `src/` for an uninstalled checkout; packaged deployments can
call `secmind_dev.v082_cli:main` directly.
