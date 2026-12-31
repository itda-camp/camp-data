// 브라우저의 개발자 도구 Console 에 붙여 넣는다. 예측을 한 번 요청하고, 걸린 시간을 span 으로 보낸다.
const hex = (n) => [...crypto.getRandomValues(new Uint8Array(n))].map((b) => b.toString(16).padStart(2, "0")).join("");
const traceId = hex(16), spanId = hex(8), began = Date.now();
const answer = await fetch("/api/predict?zone=74&trip_distance=2.5&hour=18", {
  headers: { traceparent: `00-${traceId}-${spanId}-01` },
}).then((r) => r.json());
const span = { traceId, spanId, name: "예측 요청", kind: 3,
  startTimeUnixNano: `${began}000000`, endTimeUnixNano: `${Date.now()}000000` };
const service = { key: "service.name", value: { stringValue: "browser" } };
await fetch("/v1/traces", { method: "POST", headers: { "content-type": "application/json" },
  body: JSON.stringify({ resourceSpans: [{ resource: { attributes: [service] }, scopeSpans: [{ spans: [span] }] }] }) });
console.log(traceId, answer.minutes);
