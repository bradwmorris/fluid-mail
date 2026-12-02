# Jev and decision models

[Back to Fluid Mail](../README.md)

<a id="use-jev"></a>

## Connect Jev

Fluid Mail ships with Jev integration. In the Gmail or live sample inbox,
open **Settings**, choose **OpenRouter** or **TypeSafe**, enter your provider
API key, and click **Save key**. Fluid Mail selects that provider for
processing and remembers it the next time you start Gmail mode. Your key
is stored in the app's private data directory. Use the model picker to
switch if you have connected both providers.

When you click **Process** with Jev selected, Fluid Mail sends the newest
received message in each selected thread to your chosen provider. The
request includes up to 512 characters each of sender and subject, and up to
12,000 characters of message text. Provider usage may incur charges.
[OpenRouter Jev](https://openrouter.ai/typesafe/jev-1.14) · [TypeSafe setup](https://docs.typesafe.ai/introduction/quickstart)

## How sorting works

Jev answers two questions in one request. It chooses a category from your
profile and separately answers whether the recipient owes a reply or another
step. The Action view shows messages with that flag or a Reply or Action
category. Decisions are stored separately for each model and category
profile. [Edit your categories](inbox.md#change-your-categories) ·
[Folder benchmark](benchmarks.md#folder-and-action-comparison)

## Try SideQuestions

The [fictional-mail notebook](../omni_mail/omni-mail-lab/README.md#try-jev-and-sidequestions)
teaches typed decisions, extra yes/no questions, and held-out evaluation.
The inbox uses plain Jev. The notebook runs separately from your Gmail inbox.

<a id="set-up-local-inference"></a>

## Use a local model

For local inference, model tuning, and the original Omni Mail results, see
[Omni Mail and local models](../omni_mail/README.md#set-up-local-inference).
