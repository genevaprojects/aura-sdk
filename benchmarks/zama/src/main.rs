use std::io::{self, BufRead};
use std::time::Instant;
use tfhe::{generate_keys, set_server_key, ConfigBuilder, FheBool, FheUint64};
use tfhe::prelude::*;

fn decision(amount: &FheUint64, available: &FheUint64, limit: &FheUint64) -> FheBool {
    amount.gt(0u64) & amount.le(available) & amount.le(limit)
}

fn main() {
    let start = Instant::now();
    let (client, server) = generate_keys(ConfigBuilder::default().build());
    set_server_key(server);
    println!("READY tfhe-rs-1.9.0 {}", start.elapsed().as_nanos());
    for line in io::stdin().lock().lines() {
        let values: Vec<u64> = line.unwrap().split_whitespace()
            .map(|n| n.parse::<u64>().expect("unsigned input")).collect();
        assert_eq!(values.len(), 3);
        let t = Instant::now();
        let v: Vec<_> = values.into_iter().map(|x| FheUint64::encrypt(x, &client)).collect();
        let enc = t.elapsed().as_nanos();
        let t = Instant::now();
        let answer = decision(&v[0], &v[1], &v[2]);
        let eval = t.elapsed().as_nanos();
        let t = Instant::now();
        let ok: bool = answer.decrypt(&client);
        let dec = t.elapsed().as_nanos();
        println!("RESULT {} {} {} {}", u8::from(ok), enc, eval, dec);
    }
}
