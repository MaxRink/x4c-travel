# Primary ticket transport

> **Refined 22 Dec 2026:** see [`link-v1.md`](link-v1.md) and
> [`../docs/REFINED_PLAN.md`](../docs/REFINED_PLAN.md). Superseded points:
> mTLS 1.3 is optional (signed manifest + per-object AEAD is the baseline);
> the HTTP TLS stack is wolfSSL 5.7.2, not Mbed TLS; Furble's Just Works + HMAC
> companion is not the travel link profile; micro-session caps must be measured
> (MTU 23 cannot meet 10 s for 48 kB, use 256 KiB BLE cap / cable fallback);
> the reader advertises in Direction A and enforces admission limits; extend
> existing `RadioPolicy` rather than duplicating a lease; `SM_LEGACY=n`,
> `SM_SC_ONLY=1`, `SM_LVL=4` must be verified in generated `sdkconfig.h`;
> and power thresholds are 15% unattended-off / 8–10% clear, not 5%.

Apply with spec/contract.md. The same contract serves phone and desktop. Cable is the independent recovery route. Wi-Fi ticket pull is compiled out by default. Book downloads and maintenance require their own explicit action. Do not let their retry handlers start a network session when a ticket is requested.

## Sessions

1. W23 checks both roles. Prefer the X4C as a peripheral. Freeze one service with distinct RX (write with response) and TX (indication) characteristics. Use generated 128-bit UUIDs unrelated to Furble and synthetic packet captures. Use one outstanding operation per direction first. The public advertisement is a generic discovery hint.
2. Open pairing manually for up to 60 seconds. Require numeric comparison, authenticated Secure Connections and a bond. Recheck encryption and identity after reconnect. Do not use a Bluetooth address as the principal. Scope the link requirements to travel so unrelated camera protocols can keep their existing policies.
3. W35 treats the two characteristics as a reliable ordered byte stream for reviewed mutual TLS 1.3. Verify enabled build features first. Evaluate the linked Mbed TLS stack, SSLEngine on Android and SSLObject with MemoryBIO on desktop. Device runs TLS server if supported. Pin a unique enrolled client and device identity through a trusted offline process. Enforce certificate checks, reliable time, fresh session after interruption and no early data. Keep application credentials separate from the BLE bond. If the stack cannot meet these requirements, record a blocker and retain the encrypted file path.
4. Proposed outer ATT segment uses two bytes of per-direction big-endian sequence starting at zero and the remaining ATT value for opaque stream bytes. Cap ATT value at min(negotiated MTU minus 3, 512, platform limit). At MTU 23 this leaves 18 bytes. On mismatch, transport timeout or failed confirmation, abort. Never wrap a sequence on the same connection. Roll over to a fresh authenticated session using the last durable application offset before exhaustion. A link ACK does not mean durable storage. Test forced short sequences.
5. Inside the authenticated session use bounded length-prefixed records. W35 freezes the byte vectors before client integration. Limit each record body to 4096 bytes. Stream larger manifests in bounded chunks. No unbounded allocations. Apply independent bundle protection from W10. The isolated W38 preview has its own test-only receiver and never commits. Do not send a preview if there is no active test session.
6. Exchange pending priority revocations, catalog generation and status. If generations and authenticated manifest digests agree, stop after status. Otherwise fetch a full authoritative manifest and only its absent assets. Reuse a local asset only under the same writer, reader, owner, digest, role and authorization. Revalidate it locally. Discard gaps, mismatches and foreign resumes. Query after a lost final response. Acknowledgment identifies only a durable committed generation.
7. For W39 use separate opaque subject, evidence type, observation time, source revision, commit time and last contact. Never make a Bluetooth connection or heartbeat satisfy an issuer’s online rule. Enforce freshness on wake, selection and reveal. Revoke a peer locally, clear its resumable sessions, remove the bond and require physical confirmation before takeover. Reject old callbacks using the connection generation.

## Power decisions

Reserve is the installation default. Travel is an explicit choice after measurements. Reuse an existing wake only after the local view is usable. Even a screen refresh can dominate a short transfer. Skip unchanged frames except mandatory privacy clears and ghosting resets. No background polling, pings or scheduled wake in either mode. A separate experimental RTC build may share the same capped attempt ledger. Keep it disabled in production.

Start an automatic attempt only when its measured conservative upper charge estimate fits the remaining allowance. Include setup, missed peers and shutdown. Store an attempt before discovery. Account actual cost on exit. On reset with uncertain cost, charge the full estimate and fail closed for automation until the ledger is trustworthy. Reject future times. Two consecutive automatic misses suspend automatic attempts until a deliberate authenticated sync succeeds. Success resets misses, never charge spent or recent attempt count. Respect page 57 deadlines. Preserve the radio lease while releasing a camera shutter. No scanning during a shot.

## Acceptance

| Case | Required observations |
| --- | --- |
| BT03 | Block all private data before both authentication checks. Deny Just Works, wrong writer, stale bond, a second app using the same paired host, untrusted certificate and bad clock. No silent downgrade. |
| BT04 | MTU 23 and larger. Disconnect at every boundary. Reopen from last durable offset. Duplicate final ACK is harmless. Gaps, timeout, sequence exhaustion and revoked writer close safely. Test a 4 MiB transfer across sessions. |
| BT05 | Same snapshot sends no frame data and causes no redraw. One changed 48,000-byte frame transfers only that asset plus control overhead. Apply revocations even when the remaining transfer aborts. |
| BT06 | Test 30 foreground connects per role. Capture p50, p95, failure count, peak heap and mAh. Goal p95 at most 10 seconds for one changed frame at normal MTU. Record minimum MTU separately. |
| BT07 | Keep phone off 72 hours. Recheck and replace by desktop BLE. Suppress every automatic Wi-Fi start. Kill Android mid-transfer. Reject stale timestamps. There is no periodic keepalive. |
| PW02 | No radio for local-only viewing. Under Travel use at most four 4-second automatic discovery windows per rolling day, at least 30 minutes apart. Stop after two misses. Manual discovery at most 20 seconds. Active session ends at 5 seconds without progress or 60 seconds from opening, whichever comes first. |
| PW03 | Use three comparable day traces per mode. Piggyback on ordinary wake, compare absent peer, unchanged and changed states. No unscheduled timer wake or network retry. A manual Wi-Fi control is optional. Include security and shutdown. |
| PW04 | Use seven-day soak and 72-hour phone-off test. Publish achieved battery estimate with temperature and sample count. No 21-day claim without a 21-day run. If idle alone exceeds target disable automation. |

Use scripts/power.py on a CSV containing consecutive, non-overlapping intervals. Input rows hold start and end seconds, mean battery-side current in mA, and state. A complete daily trace starts at zero and ends at 86400. Only compare traces with the same workload. The bundled arithmetic example contains invented values. No reader measurements have been taken.
