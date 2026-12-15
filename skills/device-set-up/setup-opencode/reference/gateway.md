# Government gateway provider

Cached values (not discoverable from the machine):

- Provider id `gov-gateway`, package `@ai-sdk/anthropic`, name "Gov AI Gateway".
- `baseURL`: `https://api.ai.tech.gov.sg/platform/models/v1`
- Models, each with `limit.context` 500000 and `limit.output` 64000: `bedrock.claude-sonnet-5-5` (Sonnet 5.5), `bedrock.claude-opus-5-5` (Opus 5.5), `bedrock.claude-haiku-5-5` (Haiku 5.5).
- Model references elsewhere read `gov-gateway/<model id>`.

## Key file

The key stays out of the conversation. Never print it or read it into a command's output.

- **Migrating an existing plaintext key:** extract it straight to the file, from whichever field holds it:
  `mkdir -p ~/.config/opencode/secrets && (umask 077; jq -r '(.providers // .provider)["gov-gateway"] | (.settings // .options).apiKey' ~/.config/opencode/opencode.json | tr -d '\n' > ~/.config/opencode/secrets/gov-gateway-key)`
  Then check the file is non-empty with `wc -c`, and replace the config value with `{file:~/.config/opencode/secrets/gov-gateway-key}`.
- **New key:** ask the user to run `(umask 077; pbpaste > ~/.config/opencode/secrets/gov-gateway-key)` after copying it.
- Remind the user to rotate any key that was ever printed in a session or committed.

## Shape

Write the provider in the shape the schema requires (V2: `providers.<id>.settings.apiKey` and `models`); check the config guide's Providers section, and keep `npm`/`baseURL` where the schema places them.
