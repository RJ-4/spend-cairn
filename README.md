# SpendCairn

SpendCairn is a personal expense tracker for users in India. A user logs in, records expenses, and sees what they really spent, separately from money they paid for others and expect back.

It is a non-commercial hobby project: an Android app shared directly with a few family members and friends. The code is public, but the app is not offered to the public.

**Status:** design finished. The backend, app and AI service exist as skeletons with no features yet.

## Repositories

| Repository | Contents |
|---|---|
| **spend-cairn** (this one) | Shared documents and the server setup |
| [spend-cairn-api](https://github.com/RJ-4/spend-cairn-api) | Backend: Java, Spring Boot, PostgreSQL |
| [spend-cairn-android](https://github.com/RJ-4/spend-cairn-android) | Android app: Kotlin, Jetpack Compose |
| [spend-cairn-ai](https://github.com/RJ-4/spend-cairn-ai) | AI service: Python, FastAPI, LangGraph |

The app talks only to the backend. The backend holds all the rules and data, and calls the AI service, which has no database access.

## Documents

| Document | What it answers |
|---|---|
| [Specification](docs/spec.md) | What must the app do? |
| [Technical design](docs/technical-design.md) | How is it built, deployed and tested? |
| [Build plan](docs/plan.md) | In what order is it built, how is each step proven, and how far is it? |
| [AWS setup](docs/aws-setup.md) | How are the AWS resources created and deleted? |
| [Intent](docs/intent.md) | Why does it exist? This is the original document. The specification and design win where they differ. |

## Getting the code

The other repositories are cloned inside this one, which ignores their folders:

```
git clone https://github.com/RJ-4/spend-cairn.git
cd spend-cairn
git clone https://github.com/RJ-4/spend-cairn-api.git
git clone https://github.com/RJ-4/spend-cairn-android.git
git clone https://github.com/RJ-4/spend-cairn-ai.git
```
