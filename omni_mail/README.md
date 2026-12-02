# Omni Mail and local models

Omni Mail was the original action-only inbox experiment behind [Fluid Mail](../README.md).
This guide is for people who want to run or customize a local model.
Fluid Mail ships with built-in Jev integration for its standard setup.

- [Omni Mail Lab](omni-mail-lab/README.md) has notebooks for d1-2B and Omni 600M with fictional examples.
- [Original results and methodology](research/action-only-experiment.md) cover the action-only comparison of local models and Jev.
- [WeightSpace writer notes](research/weightspace-writer.md) document the optional weight-edit experiment.

## Set up local inference

Start with stock **d1-2B** for local triage. With the shared benchmark
prompt, it missed 11 of 47 actions. Stock Omni 600M missed 26, and its
selected patch missed 22. Check d1-2B on your own mail before relying on
its labels. [Matched results](research/action-only-experiment.md#results-on-400-emails)

Start from the [Fluid Mail installation](../docs/install.md#build-the-app).
Install the optional local inference stack from the checkout root:

```sh
uv pip sync --python .venv/bin/python requirements.lock
```

Then run the d1-2B download from the checkout root. Use a second terminal if the
app is running. Hugging Face saves the pinned checkpoint in its cache.

```sh
# d1-2B (local model, about 3.84 GB)
.venv/bin/hf download LiquidAI/d1-2B \
  config.json tokenizer.json tokenizer_config.json model.safetensors LICENSE \
  --revision 652f920e544ea37f81e4b0ce89b81d4ed0da90b1
```

Download Omni 600M separately if you want to use its lab notebook.

```sh
# Omni 600M (optional for the lab, about 2.35 GB)
.venv/bin/hf download LiquidAI/d1-omni-600M \
  config.json tokenizer.json tokenizer_config.json model.safetensors LICENSE \
  --revision 02b55d7076f15129e59ab3f94783f32c4b088674
```

[d1-2B model card](https://huggingface.co/LiquidAI/d1-2B) · [Omni 600M model card](https://huggingface.co/LiquidAI/d1-omni-600M) · [Hugging Face download guide](https://huggingface.co/docs/huggingface_hub/en/guides/cli#hf-download)

For Gmail, authorize the account as usual and launch with
`.venv/bin/python -m omni_mail serve --mode gmail --model d1-2b`. To test it on fictional mail, run
`.venv/bin/python -m omni_mail serve --mode sample-model --model d1-2b`.
