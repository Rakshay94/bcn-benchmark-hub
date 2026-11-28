import { useEffect, useState } from "react";
import { BenchmarkResponse, BenchmarkResponseSchema } from "./schemas";
export function App() {
  const [data, setData] = useState<BenchmarkResponse | null>(null);
  useEffect(() => { fetch("/api/sample").then((r) => r.json()).then((j) => setData(BenchmarkResponseSchema.parse(j))); }, []);
  return (<main style={{ maxWidth: 960, margin: "0 auto", padding: 24 }}><h1>BCN Benchmark Hub — Case Margin Engine</h1>{data && <pre>{JSON.stringify(data, null, 2)}</pre>}</main>);
}
