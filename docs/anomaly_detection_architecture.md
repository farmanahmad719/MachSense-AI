# MachSense anomaly detection architecture

The inference path consumes prepared inputs, and the evaluation path consumes outcomes separately. Arrows describe responsibilities. The first diagram summarizes historical work. The last identifies future work.

## 1. Historical development

```mermaid
flowchart LR
    n0["Chronological split"] --> n1["Normal training references"] --> n2["Validation calibration"] --> n3["Three frozen roles"] --> n4["Recorded F4 evaluation"]
```

Training references came from normal training rows. Validation informed threshold choice and candidate retention. The later period had earlier exploratory exposure.

## 2. Packaging

```mermaid
flowchart LR
    n0["Original CSV and joblib"] --> n1["Check approved digests"] --> n2["Immutable file references"] --> n3["Registry v1"]
```

Package version identifies interface code. Model version identifies the bytes of the learned reference. No serialized object is rewritten.

## 3. Loading

```mermaid
flowchart LR
    n0["Candidate ID"] --> n1["Verify registry and runtime"] --> n2["Read trusted bytes once"] --> n3["Hash and restore"] --> n4["Validate fitted structure"]
```

The approved protocol digest is pinned in code. Only registered IDs are accepted. Validating the same byte buffer that is loaded avoids reopening a substituted file.

## 4. Input boundary

```mermaid
flowchart LR
    n0["Model-ready frame"] --> n1["Check schema and time types"] --> n2["Order named columns"] --> n3["Finite row mask"]
    n1 --> e["Reject invalid schema"]
    n3 --> u["Keep unavailable position"]
```

Raw telemetry requires a separate causal feature builder. Projecting by name isolates context and labels from numeric inputs.

## 5. Independent inference

```mermaid
flowchart LR
    n0["Ordered inputs"] --> n1["One selected candidate"] --> n2["Global Z or IF-C or PCA-C"] --> n3["Native model score"]
```

Construct separate engines. Global and temporal inputs have different schemas. There is no common score unit or aggregation rule.

## 6. Decision

```mermaid
flowchart LR
    n0["Finite score"] --> n1["Frozen mode cutoff"] --> n2["Strict greater than"] --> n3["Raw flag"]
    u["Missing score"] --> x["Undefined decision"]
```

Unavailable and normal remain distinct. Changing mode requires a compatible new stream.

## 7. Persistent alert

```mermaid
flowchart LR
    n0["Normal"] --> n1["Pending above cutoff"] --> n2["Active after 30 seconds"] --> n3["Interrupted or cleared"] --> n4["Fresh run"]
    n1 --> n3
    n2 --> n2
    n3 --> n0
```

Carry one object across chunks. Accept gaps up to 20 seconds. Reset on larger gaps, segment changes, missing scores or non-exceedance. Reject duplicates and reversals. Restart loses volatile history.

## 8. Explanations

```mermaid
flowchart LR
    n0["Selected model"] --> n1["Global deviation or PCA residuals or IF unavailable"] --> n2["Attach optional evidence"]
```

Explanations describe model response. Correlated channels and unknown maintenance context preclude root-cause claims.

## 9. Offline evaluation

```mermaid
flowchart LR
    n0["Frozen activations"] --> n1["Join documented events offline"] --> n2["Eligible horizons and exposure"] --> n3["Matches and workload"]
    y["Labels and event onsets"] --> n1
```

Only offline evaluation may use future events. Match a qualifying activation to its earliest eligible onset within 24 hours. Count monitored seconds in connected intervals.

## 10. Verification

```mermaid
flowchart LR
    n0["Approved identities"] --> n1["Synthetic and validation replay"] --> n2["Parity and test records"] --> n3["Final checksums"]
```

Repeatability checks the same runtime. Reproduction additionally requires correct inputs, provenance and environment. Saved test digests do not replace an authorized rerun.

## 11. Future integration

```mermaid
flowchart LR
    n0["Future causal features"] --> n1["Research scoring boundary"] --> n2["Future API and persistence"] --> n3["Future monitoring and deployment"]
```

A future streaming service would generate past-only features. FastAPI could validate requests, a database could persist state and a dashboard could display coverage and workload. Deployment requires authentication, rollback, concurrency testing and safety review. None is implemented here.
