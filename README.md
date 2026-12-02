# Fluid Mail

Fluid Mail is a read-only Gmail inbox for Mac with built-in **Jev**
integration through OpenRouter or TypeSafe. Jev puts mail into categories
you define and flags messages that need a next step. You read and sort
mail in Fluid Mail and reply or manage mail in Gmail.

## Set up with a coding agent

Clone this repository and give your coding agent this instruction:

> Follow the Fluid Mail install and Gmail guides. Build the UI, install the
> Gmail and Jev dependencies, and start the app. Guide me through Google
> authorization and entering my Jev provider key in Settings. Then show
> me how to edit the six-category template and try it on a few emails.

1. [Build and start Fluid Mail](docs/install.md#build-the-app).
2. [Authorize read-only Gmail access](docs/gmail.md#connect-gmail)
   and launch in Gmail mode.
3. [Connect Jev](docs/models.md#connect-jev). Use an OpenRouter or TypeSafe
   API key. Fluid Mail saves your provider choice locally.
4. [Try a few emails and edit your categories](docs/inbox.md#change-your-categories).
   The six starters are Reply, Action, Finance, Keep, News, and Trash.

The standard setup needs no local model downloads. **Sync mail** saves
threads on your Mac. **Process** sends the sender, subject, and message text
for the chosen emails to the Jev provider you connected.

Try the [Jev and SideQuestions notebook](omni_mail/omni-mail-lab/README.md#try-jev-and-sidequestions)
to compare plain Jev with the optimizer's selected program on fictional mail.

[Omni Mail research and local-model customization](omni_mail/README.md) ·
[Contributing](CONTRIBUTING.md) · [License](LICENSE)

<a id="results-on-400-emails"></a>
[Original Omni Mail results on 400 emails](omni_mail/research/action-only-experiment.md#results-on-400-emails)
