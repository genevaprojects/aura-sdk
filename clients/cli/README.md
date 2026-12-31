# @aura/fhe-cli

> **Synthetic inputs only.** The service receives plaintext for encryption and can return decrypted results. Use an isolated test server you control. Use verified TLS for remote connections. These examples require a compatible server and do not establish private key custody or production confidentiality.

Shell access to the Aura FHE coprocessor.

```bash
# From a reviewed repository checkout, at its root
(cd clients/typescript && npm ci --ignore-scripts && npm run build)
(cd clients/cli && npm install --ignore-scripts --no-save --package-lock=false ../typescript)
fhe() { node clients/cli/bin/fhe.js "$@"; }
fhe --help
```

```bash
fhe connect --url https://localhost:8443   # one-time setup, saved to ~/.aura-fhe/config.json
fhe health                                  # {"status":"ok"}

# Encrypt → add → decrypt
fhe enc int 25 > a.ct
fhe enc int 17 > b.ct
fhe add int "$(cat a.ct)" "$(cat b.ct)" | fhe dec int
# 42
```

`fhe call <fnName> <args>...` reaches every operation the server exposes;
typed shortcuts (`fhe add`, `fhe xor`, `fhe sqrt`, …) cover the common ones.

Stdin is accepted as `-` in any argument position:

```bash
fhe enc binary 12 | fhe call NOTCipher - | fhe dec binary
```

Run `fhe --help` for the full reference.
