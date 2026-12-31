// Synthetic example. One service receives both inputs and handles decryption.
import { connect } from "@aura/fhe-client";

const [, , aArg = "2", bArg = "1"] = process.argv;
const aliceValue = parseInt(aArg, 10);
const bobValue   = parseInt(bArg, 10);

const fhe = await connect();
const aliceCt = await fhe.encryptInt(aliceValue);
const bobCt = await fhe.encryptPublicInt(bobValue);
const sumCt = await fhe.addInt(aliceCt, bobCt);
const sum = await fhe.decryptInt(sumCt);
console.log("Sample sum", sum);
