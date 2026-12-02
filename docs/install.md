# Install Fluid Mail

[Back to Fluid Mail](../README.md)

## Build the app

On a Mac with Node.js 22 and Python 3.12, run these commands from the cloned
repository. Use [uv](https://docs.astral.sh/uv/getting-started/installation/)
to create the Python environment.

```sh
npm --prefix web ci
npm --prefix web run build
uv venv --python 3.12
uv pip install --python .venv/bin/python -r requirements-gmail.txt
```

These dependencies cover Gmail and the built-in Jev integration. To run
your own local model, follow the [Omni Mail guide](../omni_mail/README.md).

## Try the sample inbox

```sh
.venv/bin/python -m omni_mail serve
```

Open [Fluid Mail](http://127.0.0.1:8765). This sample uses fictional mail
and preset decisions. To try Jev on fictional mail, start the app with
`serve --mode sample-model` and [connect a provider key](models.md#connect-jev).
If the default port is busy, append `--port 8766` and open that port instead.

## Use your Gmail inbox

Follow [Gmail setup](gmail.md#connect-gmail) to authorize your account and
start the app. Fluid Mail saves synced mail and decisions in SQLite on
your Mac. Each Gmail account has its own local data directory.
