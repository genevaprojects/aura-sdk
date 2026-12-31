# Quickstart

> **Synthetic inputs only.** The service receives plaintext for encryption and can return decrypted results. Use an isolated test server you control. Use verified TLS for remote connections. These examples require a compatible server and do not establish private key custody or production confidentiality.

Start with a reviewed copy of this repository. Run each setup block from the repository root. The local setup does not require a public package release.

---

## 1. Point at a coprocessor

You need a compatible Aura FHE coprocessor reachable over HTTPS.

By default every client uses:

```text
https://localhost:8443
```

Health check:

```bash
curl https://localhost:8443/health
```

You can also override the URL with `AFHE_API_URL` or a client-specific `baseUrl`
option.

---

## 2. Pick a client

### TypeScript

```bash
# From a reviewed repository checkout, at its root
(cd clients/typescript && npm ci --ignore-scripts && npm run build)
# Install into a separate Node project using the absolute path to the built clients/typescript directory.
node -e "console.log(typeof require('./clients/typescript').connect)"
```

```ts
import { connect } from '@aura/fhe-client'

const fhe = await connect()
const a = await fhe.encryptInt(25)
const b = await fhe.encryptInt(17)
const sum = await fhe.addInt(a, b)

console.log(await fhe.decryptInt(sum)) // "42"
```

### Go

```bash
# From a reviewed repository checkout, at its root
(cd clients/go && go build ./...)
# The example module uses this local checkout.
(cd examples/02-hello-fhe-go && go build -o /dev/null .)
```

```go
c, _ := afhe.Connect(ctx)
a, _ := c.EncryptInt(ctx, "25")
b, _ := c.EncryptInt(ctx, "17")
sum, _ := c.AddInt(ctx, a, b)
pt, _ := c.DecryptInt(ctx, sum)
```

### Python

```bash
# From a reviewed repository checkout, at its root
python -m pip install ./clients/python
```

```python
from aura_fhe import connect

fhe = connect()
print(fhe.decrypt_int(fhe.add_int(fhe.encrypt_int(25), fhe.encrypt_int(17))))
```

### CLI

```bash
# From a reviewed repository checkout, at its root
(cd clients/typescript && npm ci --ignore-scripts && npm run build)
(cd clients/cli && npm install --ignore-scripts --no-save --package-lock=false ../typescript)
fhe() { node clients/cli/bin/fhe.js "$@"; }
fhe --help
fhe connect
fhe enc int 25 > a.ct
fhe enc int 17 > b.ct
fhe add int "$(cat a.ct)" "$(cat b.ct)" | fhe dec int
```

---

## 3. Generate and load keys

Recommended keygen profile:

```json
{
  "m": 2,
  "n": 4,
  "q": 2147483647,
  "p": 512,
  "delta": 0.001
}
```

See [KEY_MANAGEMENT.md](KEY_MANAGEMENT.md) for the exact request bodies and
loading flow.

---

## 4. Common pitfalls

### TLS errors on localhost

The SDK auto-trusts self-signed certificates only for `localhost`. If you point
at another host, install a valid certificate. The clients reject redirects.

### Keys not loaded

`connect()` auto-loads:

- `file/skb`
- `file/pkb`
- `file/dictb`

If your files live elsewhere, pass explicit key paths.

### Domain mismatch

Do not mix `int`, `float`, `string`, and `binary` ciphertexts in one operation.

---

## Next steps

- Examples: [`examples/`](../examples/)
- Protocol: [PROTOCOL.md](PROTOCOL.md)
- Key custody: [KEY_MANAGEMENT.md](KEY_MANAGEMENT.md)
- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
