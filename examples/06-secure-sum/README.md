# 06 — Two inputs on one test server

**Synthetic inputs only.** The service receives plaintext for encryption and can return decrypted results. Use an isolated test server you control. Use verified TLS for remote connections. These examples require a compatible server and do not establish private key custody or production confidentiality.

Build the local TypeScript client first, then run in this directory.

```bash
npm install --ignore-scripts --package-lock=false
node index.js 2 1
```

One process submits both sample numbers to the same server. It requests standard encryption and public-key encryption, adds the ciphertexts and requests decryption. The expected result is 3. A participant who knows one input and the sum can infer the other input.
