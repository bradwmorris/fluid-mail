# Use the inbox

[Back to the Fluid Mail walkthrough](../README.md)

## Sync and process mail

1. Open [Fluid Mail](http://127.0.0.1:8765) and click **Sync mail** to pull
   up to 50 inbox threads per Gmail account. Open a row in **Inbox** to read
   the conversation. New mail appears as **Unprocessed** for the selected
   model until you process it.
2. Tick a few familiar emails and click **Process selected**. Include
   messages from several folders and some where you owe a reply or a step.
3. Check each folder assignment and open **Action** to see messages the
   model flagged, plus messages filed as Reply or Action. These messages
   have an amber flag. Once you’ve checked those decisions, click **Process
   remaining** to run the model on the rest.

**Unprocessed** shows what’s waiting for the selected model. Each model and
folder profile keeps its own decisions. The folders are views within Fluid
Mail. A message in the **Trash** view stays in Gmail.

## Define your own folders

Save a JSON file with two to twelve folders. Give each folder a stable ID, a
display label, and a short description of what belongs there.

```json
{
  "buckets": [
    {
      "id": "billing",
      "label": "Billing",
      "description": "Invoices, receipts, refunds, and other billing mail."
    },
    {
      "id": "everything-else",
      "label": "Everything else",
      "description": "Messages that do not belong in Billing."
    }
  ]
}
```

Add `--bucket-profile path/to/folders.json` to your `serve` command in Gmail
or sample-model mode. The Action view includes flagged mail across all folders. This
command tries your profile on fictional mail with stock d1-2B.

```sh
python -m omni_mail serve --mode sample-model --model d1-2b --bucket-profile path/to/folders.json
```

To use the earlier Action / No Action mode, start Fluid Mail with `--binary`.

## Compare stock d1-2B with JEV
1. Pick three to five borderline emails. Try a payment notice that could be
   a receipt or a failed charge, a follow-up where it’s unclear who owes
   the next step, or a reminder that sounds urgent. Decide how you’d label
   each one before looking at either model’s result.
2. In **Inbox**, choose **d1-2B** with its original profile, tick those
   threads, and click **Process selected**. Jot down each label.
3. [Connect a JEV provider](models.md#use-jev) if you haven’t already. Switch to
   **JEV**, select the same threads again, and click **Process selected**.
   Choose email text you’re comfortable sending to your provider.
4. Compare the folder assignments and action flags against your own
   labels. Check which model missed a real action or flagged something
   you’d ignore. Switch between models to revisit their saved decisions.
