# AURA FHE SDK

Build a client for the AURA coprocessor and check the results of encrypted financial decisions.

**Developer preview** · TypeScript · Go · Python · CLI

[Quickstart](docs/QUICKSTART.md) · [Protocol](docs/PROTOCOL.md) · [Decision tests](benchmarks) · [Security](SECURITY.md) · [MCP adapter](https://github.com/aurafhe-official/mcp)

> **Use synthetic data only.** The HTTP clients send plaintext to the server for encryption and request decryption from the service. Use an isolated test server with verified TLS. These examples cannot establish client-only custody or production confidentiality.

## Start with a check you can reproduce

```sh
python3 benchmarks/run.py validate
```

This offline command checks the 13 expected decisions. No server, funding or credentials are required. For real encrypted execution on a local CPU, follow the [TFHE-rs reference instructions](benchmarks/README.md). The AURA engine requires a separate approved owner integration.

| Integration | What this checkout provides |
| --- | --- |
| Exchange order checks | Seven decision cases covering balance and order limits |
| Lending checks | Six cases covering remaining credit, policy caps and unsigned 64-bit boundaries |
| HTTP integration | Typed clients and a CLI for a compatible service |
| [AURA Compute](https://compute.afhe.io) | Recorded sandbox examples with no financial settlement |

## Choose a client

Run setup commands from a clean checkout. Use a compatible test server for the network examples. Keep keys and engine binaries out of the repository. See [release checks](PUBLIC-RELEASE.md) before contributing.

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
import afhe "github.com/aurafhe/fhe-client/clients/go"

c, _ := afhe.Connect(ctx)
a, _ := c.EncryptInt(ctx, "25")
b, _ := c.EncryptInt(ctx, "17")
sum, _ := c.AddInt(ctx, a, b)
pt, _ := c.DecryptInt(ctx, sum)

fmt.Println(pt) // "42"
```

### Python

```bash
# From a reviewed repository checkout, at its root
python -m pip install ./clients/python
```

```python
from aura_fhe import connect

fhe = connect()
a = fhe.encrypt_int(25)
b = fhe.encrypt_int(17)

print(fhe.decrypt_int(fhe.add_int(a, b)))  # "42"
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

## What the SDK covers

- Encrypt / decrypt for `int`, `float`, `string`, `binary`
- Public-key encryption
- Arithmetic, bitwise, compare, string, and scientific operations
- Signing / verification
- Generic escape hatch: `call(fn, args)`

All clients expose the same protocol surface in language-idiomatic form.

---

## Repository layout

```text
clients/
  typescript/   @aura/fhe-client
  go/           github.com/aurafhe/fhe-client/clients/go
  python/       aura-fhe
  cli/          @aura/fhe-cli

examples/
  01-hello-fhe-node/
  02-hello-fhe-go/
  03-hello-fhe-python/
  04-browser/
  05-cli/
  06-secure-sum/

docs/
  QUICKSTART.md
  WALKTHROUGH.md
  PROTOCOL.md
  KEY_MANAGEMENT.md
  ARCHITECTURE.md
```

---

## Running against a server

Point the SDK at an isolated test service you control.

- local default: `https://localhost:8443`
- override with `AFHE_API_URL`
- or pass `baseUrl` / `BaseURL` / `base_url`

`connect()` also auto-loads the standard key paths by default:

- `file/skb`
- `file/pkb`
- `file/dictb`

---

## Links

- Docs: [docs.afhe.io](https://docs.afhe.io)
- Project: [afhe.io](https://afhe.io)
- Issues: [github.com/genevaprojects/aura-sdk/issues](https://github.com/genevaprojects/aura-sdk/issues)

## License

MIT
