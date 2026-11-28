//! Test helper for the pinned Shirudo summary corpus. Copy into tests/support/.
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{fs, path::Path};

const MANIFEST_SHA256: &str = "0f34d9dfbddcbe7d341fb2a6e447f6819d7209d0a4cb267c0701f5b9ef3a4de1";

/// Return the seven fields as a JSON object or a profile error category.
/// The adapter belongs to the crate under test. A panic fails the test.
pub fn replay(fixtures: &Path, read: impl Fn(&[u8]) -> Result<Value, &'static str>) {
    let manifest = fs::read(fixtures.join("summary-v1.json")).expect("read pinned manifest");
    assert_eq!(format!("{:x}", Sha256::digest(&manifest)), MANIFEST_SHA256);
    let manifest: Value = serde_json::from_slice(&manifest).expect("parse pinned manifest");
    assert_eq!(manifest["profile"], "shirudo-status-summary-v1");
    let cases = manifest["cases"].as_array().expect("manifest cases");
    for case in cases {
        let name = case["name"].as_str().expect("case name");
        let input = if let Some(file) = case["file"].as_str() {
            let bytes = fs::read(fixtures.join(file)).expect("read original report");
            assert_eq!(format!("{:x}", Sha256::digest(&bytes)), case["sha256"].as_str().unwrap(), "{name}");
            bytes
        } else if let Some(hex) = case["hex"].as_str() {
            assert_eq!(hex.len() % 2, 0, "{name}");
            (0..hex.len()).step_by(2)
                .map(|i| u8::from_str_radix(&hex[i..i + 2], 16).expect("hex byte"))
                .collect()
        } else {
            case["text"].as_str().expect("case text").as_bytes().to_vec()
        };
        let expected = match case.get("want") {
            Some(summary) => Ok(summary.clone()),
            None => Err(case["error"].as_str().expect("error category")),
        };
        assert_eq!(read(&input), expected, "{name}");
    }
    eprintln!("{} cases passed at manifest {MANIFEST_SHA256}", cases.len());
}
