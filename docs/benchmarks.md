# Fluid Mail benchmarks

[Fluid Mail](../README.md)

## Folder and action comparison

The folder classifier predicts one of six folders and independently scores
whether the recipient owes a reply or another step. The baseline compares
stock d1-2B with stock Jev on the same 100 archived, reviewed emails. The
archive has six folder labels and a separate action label. Those examples
were used in earlier Omni Inbox Lab work. Keep related threads and templates
together when putting together a new test.

Report exact folder matches for each category, missed actions, false
alerts, and the action penalty of two points per miss and one per false
alert. The earlier binary comparison below used a different dataset.

Run the benchmark from the checkout with the same reviewed CSV for both
models. The CSV needs `sender`, `subject`, `body`, `folder_label`, and
`needs_action`. The benchmark prints aggregate counts and timing. Omit
`--csv` to use the fictional sample.

```sh
python -m omni_mail.benchmark_buckets --model d1-2b --csv path/to/reviewed-mail.csv
python -m omni_mail.benchmark_buckets --model jev-openrouter --csv path/to/reviewed-mail.csv
```

The Jev command sends the three message fields to the configured provider.
When comparing the models, the benchmark applies the same character limits
to both sets of inputs.
