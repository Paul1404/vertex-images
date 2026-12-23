# Stalwart 1.3.1 candidate

Leave the draft unmerged. The scheduled build planner uses the main branch
commit in unrelated image tags. The PR job has no registry write access.
It checks out upstream v1.3.1 at 711a43325094162de8aec4ad58bd404d1018ddf8.
Keep the default enterprise feature for migration compatibility. Compile Keep
but use Redis for coordination and caching during rehearsal.

The auth patch consumes existing marked bcrypt verifiers. It does not expose
an import API. Imported secrets must be nonempty and at most 72 bytes without
NUL. Confirm this limit against synthetic migration fixtures before use.
The SMTP test exercises classification and the delivery retry decision.
A queue test still needs a controlled resolver and an isolated relay sink.

Run the protocol client only with synthetic data in the same loopback-only
Linux namespace as the server. Provide an isolated test CA for the IP SAN
127.0.0.1 and implicit TLS listeners on 1993 and 1465. Run
`python3 protocols.py fixture-ca.pem < fixtures.json` with an ephemeral JSON
object keyed by the fixture names in `matrix`. Seed the corresponding users
in example.invalid before running. The user account needs separate native,
imported, native-shaped imported and IMAP-only credentials. The alias on
that account must deny login. The allowed alias belongs to a second account.
Use a separate primary for shaped, enable TOTP for mfa and remove the revoked
credential before the probe. Never supply real accounts or recovered secrets.
The mock tests check client behavior only.
