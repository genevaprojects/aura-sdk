# Encrypted decisions • 13-case protocol

[Inputs and expected decisions](cases.json) · [Runner](run.py) · [TFHE-rs worker](zama/src/main.rs)

Can an exchange check an order or a lender check a borrowing request without exposing the amounts to the evaluator? This suite checks the result of that decision. A separate security review must establish where plaintext and keys are visible.

| Workload | Inputs in wire order | Cases |
| --- | --- | ---: |
| Pre-trade eligibility | order size, available balance, order limit | 7 |
| Borrowing eligibility | requested amount, credit remaining, policy cap | 6 |

Every input is an unsigned 64-bit integer encoded as a decimal string. Accept only a positive amount within **both** inclusive limits. Each request returns a single encrypted decision. Test inputs cover zero, equal limits, insufficient balance, policy rejection, six frozen random examples and the largest unsigned 64-bit integer. There are six expected approvals and seven rejections.

## Validate the fixture

From this directory, with Python 3.10 or later, run the following command. It verifies the locked inputs and plaintext expectations. It performs no encrypted computation.

```sh
python3 run.py validate
```

## Run the independent CPU reference

Use Linux, Rust 1.91.1 or newer and a clean checkout. The reference uses Zama's [TFHE-rs](https://docs.zama.org/tfhe-rs/get-started) 1.9.0 library. It runs locally, without a wallet, blockchain, remote API or protocol fees.

```sh
cargo build --locked --release --manifest-path zama/Cargo.toml -j 4
RAYON_NUM_THREADS=4 python3 run.py zama \
  --worker zama/target/release/aura-tfhe-reference \
  --hardware "describe the actual CPU and allocation" --rounds 3 \
  --output /tmp/tfhe-run.json
```

The worker encrypts all three inputs afresh, evaluates the two bounds and positivity on ciphertexts, then decrypts the decision. Owner and evaluator share a process for this local experiment. This cannot establish production isolation. The runner sends no expected answers or case identifiers to the worker. Each result must match before the run can complete.

## Run a candidate engine privately

Use an independently approved local owner executable. Run this in an isolated workspace with no production keys or user data. The wrapper must encrypt on the owner side, use only encrypted operands at the evaluator, and decrypt the returned decision locally. Keep owner code, binaries, credentials, configuration and run files outside the repository.

```sh
python3 run.py aura --worker "$OWNER_EXECUTABLE" \
  --approved-sha256 "$REVIEWED_BINARY_DIGEST" --scope remote \
  --hardware "describe the evaluator and link" --rounds 3 \
  --output /tmp/aura-run.json
```

The process receives synthetic plaintext on **local standard input**. Never forward this stream directly to a service. It must print `READY aura-fhe SETUP_NS` once, then read one space-separated triple per line. Return `RESULT BIT ENCRYPT_NS EVALUATE_NS DECRYPT_NS` per request. Times are positive integer nanoseconds. BIT is 0 or 1. In remote mode the evaluation interval includes the round trip. Do not use a recorded sandbox, hosted plaintext encryption or a simulated result. A self-reported identifier and timings do not attest execution. Review the worker, request boundaries, evaluation key and server build independently.

## Read a run

One cold start and one unmeasured warm-up precede three serial rounds in deterministic shuffled order. The output records every measured decision, independent wall time, worker phase durations, median, nearest-rank p95 and serial throughput. Setup and warm-up are separate. Report the complete run including failures. Three rounds are a smoke test. Repeat with a larger sample before making a performance claim.

* Only compare like-for-like runs. Match security assumptions, precision, operations, host allocation, concurrency, measurement boundaries, build settings and number of repetitions. A remote round trip and a local CPU evaluation have different boundaries.
* Optional `--hourly-usd` accepts a documented price for the full measured allocation. Modeled cost per 1,000 equals total measured wall seconds × hourly price × 1,000 ÷ (3,600 × completed decisions). Without a rate, the cost is unset. This model assumes continuous serial utilization and excludes setup, idle time, network charges, chain fees and protocol services.
* Correct output alone does not demonstrate confidentiality, superior performance, transaction finality or financial settlement. No AURA versus Zama ranking has been established.
