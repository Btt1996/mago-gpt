# ⚠️ DRAFT — NOT LEGAL ADVICE — DO NOT PUBLISH AS-IS ⚠️

> **This is a DRAFT privacy policy prepared as a starting point for MAGO GPT.
> It is NOT legal advice, was NOT written or reviewed by a lawyer, and must be
> reviewed — and where necessary rewritten — by a qualified legal professional
> in the applicable jurisdiction before it is published or relied upon.**
> Bracketed `[TODO: …]` items are facts only the operator can supply; the
> policy is incomplete until every one of them is resolved.

# MAGO GPT — Privacy Policy (DRAFT)

**Last updated:** [TODO: date of publication]
**Operator:** [TODO: legal name of the operator — individual or entity]
**Contact for privacy questions:** [TODO: email address or other contact channel]
**Service:** MAGO GPT, a multilingual AI chat assistant for Tunisian Derja,
Arabic, French and English ("the Service").

This policy describes what data the Service actually processes **as the
software exists today**. It will need to be updated whenever the Service's
data practices change (in particular if user accounts or server-side
long-term storage are introduced).

## 1. What we collect and process

### 1.1 Messages you type
When you send a message, the text of your message and the recent messages in
the same conversation (up to the last 20 messages) are sent from your browser
to our API server, and from there to **Google's Gemini API** (Google AI
Studio), which generates the reply. **Your messages are therefore processed
by Google** under Google's own terms and privacy policy for that API:
[TODO: insert the exact Google Gemini API / AI Studio terms and privacy links
that apply to the operator's account, after verifying which terms govern the
API key in use].

Do not type anything into the Service that you would not want processed by a
third-party AI provider in this way.

### 1.2 Conversation storage — on your device
The Service stores your conversation history (the full text of your messages
and the replies) in **your own browser's local storage** (`localStorage`, key
`mago-convs`) so you can see past conversations. This copy:

- stays on your device and is not, by itself, transmitted anywhere;
- remains there **indefinitely** until you clear it (see §4 for how);
- is visible to anyone who uses the same browser profile on that device.

### 1.3 Conversation storage — on our server
To give the AI model context within a conversation, the server keeps the
current conversation's messages in its **memory only**. As the Service exists
today:

- nothing is written to a database or disk;
- the server copy is **lost when the server restarts**, and is not backed up;
- you can delete a conversation's server copy via the deletion controls
  described in §4 [TODO: confirm this sentence once the delete-all control
  described in `docs/deployment.md` §7 exists in the UI — today deletion is
  available via the API but there is no in-product delete-all button].

[TODO: if/when the persistent-storage plan in `docs/deployment.md` §5 is
implemented, replace this section with the actual storage location, retention
period, and backup practice. Do not publish this draft's "memory only"
wording after persistence has been switched on.]

### 1.4 Technical data processed automatically
- **IP address:** the API server uses your IP address in memory to enforce a
  per-IP rate limit (abuse prevention). These rate-limit records are kept in
  memory only and are not written to disk as the Service exists today.
- **Hosting/platform logs:** the Service is hosted by third-party platforms
  [TODO: name the actual hosting providers once chosen — e.g. the web host
  and API host from `docs/deployment.md` §1]. Those providers may keep their
  own technical logs (such as request timestamps and IP addresses) under their
  own policies.
- **Language selection:** the language option you pick in the interface is
  sent with each message so the reply can be in that language.

### 1.5 What we do NOT collect (as the Service exists today)
- No user accounts, names, or email addresses are collected — there is no
  sign-up.
- No payment information.
- No advertising trackers, analytics cookies, or third-party marketing tools
  are included in the Service's own code. [TODO: re-verify this sentence at
  publication time against the deployed build, including anything the hosting
  platform injects.]

## 2. Why we process this data

Solely to operate the Service: to generate replies to your messages, to keep
conversational context within a conversation, to display your history to you
on your device, and to protect the Service against abuse (rate limiting). We
do not sell personal data, and we do not use your messages for advertising.
[TODO: state explicitly whether messages are or are not used to train models
by the operator. Note separately that Google's use of API data is governed by
Google's terms referenced in §1.1 — verify and describe accurately; the free
tier's data-use terms may differ from paid tiers.]

## 3. Who receives your data

- **Google** (Gemini API / Google AI Studio), as described in §1.1 — this is
  inherent to how the Service generates replies.
- **Hosting providers** [TODO: name them], who process technical data needed
  to serve the website and API.
- No other recipients, except where disclosure is required by law
  [TODO: jurisdiction-specific wording to be supplied on legal review].

## 4. Your choices and controls

- **Delete your on-device history:** clear the site's data in your browser
  settings (this deletes the `localStorage` copy described in §1.2).
  [TODO: once available, describe the in-product "delete all conversations"
  control here instead/additionally.]
- **Delete a conversation's server copy:** [TODO: describe the working
  in-product control once it exists; until then this draft must not promise a
  control that users cannot reach.]
- **Stop processing entirely:** stop using the Service; messages already sent
  to Google were processed under Google's terms at the time of sending.
- For any other request about your data (access, correction, deletion),
  contact [TODO: privacy contact from the header]. [TODO: legal review to
  confirm which data-protection rights apply — e.g. Tunisian Organic Law
  No. 2004-63 on personal data protection and, if the Service is offered to
  people in the EU, the GDPR — and to state response procedures accurately.]

## 5. Retention

- Browser copy: until you clear it (§1.2).
- Server copy: until the server process restarts or you delete it (§1.3).
- Rate-limit records: in memory, short-lived (§1.4).
[TODO: replace with the real retention schedule if persistence, logging, or
accounts are introduced — see `docs/deployment.md` §§5–7.]

## 6. Security

Messages are transmitted over HTTPS between your browser, our API, and
Google's API [TODO: confirm HTTPS is enforced on all deployed endpoints
before publishing this sentence]. No system is perfectly secure; the
server-side design currently minimises retention by keeping conversations in
memory only.

## 7. Children

[TODO: state the intended minimum age / audience for the Service and any
restrictions, on legal advice. The Service has no age-verification mechanism
as it exists today — do not claim one.]

## 8. Changes to this policy

If this policy changes, the updated version will be published at
[TODO: stable URL of the published policy] with a new "last updated" date.
[TODO: describe how users will be notified of material changes, if at all.]

## 9. Governing law

[TODO: jurisdiction and governing law — to be completed on legal advice,
e.g. the laws of Tunisia, and the competent supervisory authority, if any.]
