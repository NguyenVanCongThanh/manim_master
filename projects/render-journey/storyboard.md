# When is a render safe to publish?

For Python developers familiar with subprocesses. Follow one staged file. The prior final remains visible until the new file passes its probe.

|Time|Initial state and trigger|Objects, route and intermediate|End state and prediction|
|---|---|---|---|
|0–4|Old file at final. Start a render|One dot moves from source to staging|Temporary file exists separately|
|4–9|Probe starts|Follow the candidate to the probe, camera moves in|The check precedes publication|
|9–13|Failed probe|Restore context, mark failed candidate and trace a retry arc|Old final survives failure|
|13–20|User retries and probe passes|New dot follows the same path, old file moves to backup before new file arrives|Staged file becomes final|
