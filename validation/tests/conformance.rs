#[path = "support/summary_v1.rs"]
mod summary_v1;

use serde_json::Value;
use std::{io::Write, path::PathBuf, process::{Command, Stdio}};

fn fixtures() -> PathBuf {
    std::env::var_os("SHIRUDO_CONFORMANCE_DIR").unwrap().into()
}

fn reference(bytes: &[u8]) -> Result<Value, &'static str> {
    let mut child = Command::new("python3")
        .arg("tests/support/reference.py")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(bytes).unwrap();
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    let response: Value = serde_json::from_slice(&output.stdout).unwrap();
    match response["error"].as_str() {
        Some("invalid") => Err("invalid"),
        Some("limit") => Err("limit"),
        Some("unsupported_schema") => Err("unsupported_schema"),
        None => Ok(response["want"].clone()),
        other => panic!("unknown outcome {other:?}"),
    }
}

#[test]
fn shared_summary_profile() {
    summary_v1::replay(&fixtures(), reference);
}

#[test]
#[should_panic(expected = "operator")]
fn identifies_incorrect_case() {
    summary_v1::replay(&fixtures(), |_| Err("invalid"));
}
