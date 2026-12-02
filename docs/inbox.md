# Use the inbox

[Back to Fluid Mail](../README.md)

## Sync and process mail

1. Open [Fluid Mail](http://127.0.0.1:8765) and click **Sync mail** to pull
   up to 50 inbox threads per account. Open a row to read the conversation.
   New mail appears as **Unprocessed** for the selected model.
2. With [Jev connected](models.md#connect-jev), tick a few familiar emails
   and click **Process selected**. Include both routine mail and things that
   need a reply or another step.
3. Check the category assignments and look in **Action**. Once you’ve
   reviewed these decisions, click **Process remaining** for the rest.

Categories are views within Fluid Mail. A message assigned to Trash stays
in Gmail.

<a id="define-your-own-folders"></a>

## Change your categories

Fluid Mail starts with **Reply, Action, Finance, Keep, News, and Trash**.
Copy the [six-category template](examples/categories.json) to a private
location and ask your coding agent to adapt the copy. For example, you could
replace Finance with **Billing** and describe it as “Invoices, receipts,
refunds, and other billing mail.” A paid receipt and an unpaid invoice can
then share that category, while Jev can still flag the unpaid invoice for
action.

```sh
mkdir -p "$HOME/.config/fluid-mail"
cp -n docs/examples/categories.json "$HOME/.config/fluid-mail/categories.json"
```

Keep 2–12 categories, each with a distinct lowercase `id`, a display
`label`, and a short `description` of what belongs there. Keep an ID
stable when renaming a category. Avoid reusing the special `reply` and
`action` IDs for unrelated categories because the Action view includes
both.

Restart Fluid Mail with your edited file:

```sh
.venv/bin/python -m omni_mail serve --mode gmail \
  --bucket-profile "$HOME/.config/fluid-mail/categories.json"
```

When you change a profile, Fluid Mail starts a new set of decisions for it.
Run **Process selected** on a few messages to check the new definitions.
