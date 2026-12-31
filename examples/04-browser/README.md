# 04 — Browser test

**Synthetic inputs only.** The service receives plaintext for encryption and can return decrypted results. Use an isolated test server you control. Use verified TLS for remote connections. These examples require a compatible server and do not establish private key custody or production confidentiality.

Run from the repository root. Serve only the example folder. Use a trusted certificate and allow the test origin on your own server.

```bash
(cd clients/typescript && npm ci --ignore-scripts && ./node_modules/.bin/tsc --module ES2020 --moduleResolution node --declaration false --outDir ../../examples/04-browser/build)
python -m http.server 3000 --bind 127.0.0.1 --directory examples/04-browser
```

Open http://127.0.0.1:3000. This example uses local JavaScript without a package CDN. A server with compatible keys must be ready before connecting.
