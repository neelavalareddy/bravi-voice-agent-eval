# bravi-voice-agent-eval

A synthetic regression/eval pack for home-services voice agents: 96 invented
inbound-call transcripts (shutters, windows, HVAC, solar) with ground-truth
labels, scored on lead qualification, quote-spec extraction, callback
booking, headbox constraint safety (250mm ≤ 2250mm; 300mm ≤ 2900mm — the
public example on bravi.app), price grounding against a synthetic catalog,
and CRM follow-up creation.

**All data is synthetic.** Transcripts, catalog, and prices were invented for
this prototype; no Bravi or customer data is used. Stdlib-only, offline,
deterministic.

## Run
```
python3 eval_harness.py            # prints the sample report
python3 -m unittest discover -s tests -v
```
The built-in baseline agent is deliberately imperfect (always picks the
250mm headbox, always quotes, drops CRM tasks for quote-only leads) so the
report shows real failure categories. Swap in a real agent by passing any
`agent(case) -> dict` to `evaluate()`.

Built by Neel Avalareddy (Purdue AI). Related shipped work: Callenzo's
real-time voice pipeline (Twilio/Deepgram/OpenAI/ElevenLabs) and Classify's
two-layer LLM-judge eval pipeline.
